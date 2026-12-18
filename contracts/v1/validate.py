#!/usr/bin/env python3
"""Offline validation of new changes to a Top Heroes V3 account."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
from jsonschema import Draft7Validator

MISSING = object()

def bad_number(raw):
    raise ValueError('Non-JSON numeric value: ' + raw)

def finite_float(raw):
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError('Number does not fit a finite JSON input')
    return value

def unique_object(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError('Object contains duplicate JSON keys')
    return result

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),
                      parse_constant=bad_number, parse_float=finite_float,
                      object_pairs_hook=unique_object)

def equivalent(a, b):
    if a is MISSING or b is MISSING:
        return a is b
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)

def get(obj, path):
    try:
        for component in path:
            obj = obj[int(component)] if isinstance(obj, list) else obj[component]
        return obj
    except (TypeError, KeyError, ValueError, IndexError):
        return MISSING

def changed(a, b, path=()):
    if isinstance(a, dict) and isinstance(b, dict):
        for key in a.keys() | b.keys():
            yield from changed(a.get(key, MISSING), b.get(key, MISSING), (*path, str(key)))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from changed(x, y, (*path, str(i)))
    elif not equivalent(a, b):
        yield path

def pointer(path):
    return ''.join('/' + part.replace('~', '~0').replace('/', '~1') for part in path)

def unpointer(value):
    if not value.startswith('/') or re.search(r'~(?![01])', value):
        raise ValueError('--allow requires a valid non-root JSON Pointer')
    return tuple(part.replace('~1', '/').replace('~0', '~') for part in value[1:].split('/'))

def structural(data, validator):
    issues = set()
    for e in validator.iter_errors(data):
        path = tuple(map(str, e.path))
        if e.validator == 'additionalProperties' and isinstance(e.instance, dict):
            props = e.schema.get('properties', {})
            patterns = e.schema.get('patternProperties', {})
            for key in e.instance:
                if key not in props and not any(re.search(p, key) for p in patterns):
                    issues.add(((*path, key), 'undeclared field'))
        else:
            issues.add((path, 'schema: ' + str(e.validator)))
    return issues

def cross_rules(a):
    if not isinstance(a, dict):
        return set()
    issues = set()
    def fail(path, err):
        issues.add((tuple(path.split('/')), err))
    def obj(value):
        return value if isinstance(value, dict) else {}
    def seq(value):
        return value if isinstance(value, list) else []
    def known(field):
        field = obj(field)
        return field.get('value') if field.get('status') in ('observed', 'reported') else None

    heroes, guardians = set(), set()
    for q in ('q1', 'q2', 'q3'):
        queue = obj(a.get(q))
        for hero in seq(queue.get('heroes')):
            id_ = obj(hero).get('id')
            if type(id_) is int:
                if id_ in heroes:
                    fail(q+'/heroes', 'hero already assigned in a queue')
                heroes.add(id_)
        for id_ in seq(queue.get('guardianIds')):
            if type(id_) is int:
                if id_ in guardians:
                    fail(q+'/guardianIds', 'guardian already assigned in a queue')
                guardians.add(id_)
    for key, hero in obj(a.get('heroBench')).items():
        id_ = obj(hero).get('id')
        if type(id_) is int and (str(id_) != key or id_ in heroes):
            fail('heroBench/'+key, 'bench ID must match key and be unassigned')

    level = known(obj(a.get('buildings')).get('117'))
    tier = a.get('castleBrilliance')
    if type(tier) is int and 1 <= tier <= 8 and type(level) in (int, float):
        bottom = 40 + 5*tier
        if not bottom <= level <= min(80, bottom+4):
            fail('castleBrilliance', 'known Castle level conflicts with the badge')

    for key, detail in obj(a.get('runeRefinement')).items():
        rune = obj(obj(a.get('runes')).get(key))
        if obj(detail).get('level') != rune.get('value'):
            fail('runeRefinement/'+key, 'refinement level must match current rune level')

    owned = obj(a.get('cosmeticItems'))
    for field, tab in (('activeCastleSkinId','castleSkin'),('activeCastleEffectId','castleEffect'),
                       ('activeCastleAuraId','castleAura')):
        candidate = a.get(field)
        if isinstance(candidate, str) and candidate not in obj(owned.get(tab)):
            fail(field, 'equipped cosmetic must be recorded as owned')

    def check_ids(items, path):
        ids = [obj(item).get('id') for item in seq(items)]
        ids = [i for i in ids if isinstance(i, str)]
        if len(set(ids)) != len(ids):
            fail(path, 'duplicate goal, phase or milestone ID')
    check_ids(a.get('goals'), 'goals')
    for i, goal in enumerate(seq(a.get('goals'))):
        path = f'goals/{i}/phases'
        check_ids(obj(goal).get('phases'), path)
        for j, phase in enumerate(seq(obj(goal).get('phases'))):
            m = obj(phase).get('milestones')
            check_ids(m, f'{path}/{j}/milestones')
            for k, item in enumerate(seq(m)):
                item = obj(item)
                if obj(item.get('target')).get('family') == 'research-set' and not (item.get('queue') or obj(goal).get('queue')):
                    fail(f'{path}/{j}/milestones/{k}/queue','research program milestone requires a queue')
    return issues

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('account', help='candidate account snapshot, not an API envelope')
    parser.add_argument('--baseline', help='unchanged current account for legacy compatibility')
    parser.add_argument('--allow', action='append', default=[], metavar='JSON_POINTER',
                        help='allow changes only under these paths (requires --baseline)')
    args = parser.parse_args()
    if args.allow and not args.baseline:
        parser.error('--allow requires --baseline')
    schema = load(Path(__file__).with_name('account.schema.json'))
    validator = Draft7Validator(schema)
    candidate = load(args.account)
    problems = structural(candidate, validator) | cross_rules(candidate)
    if args.baseline:
        current = load(args.baseline)
        old = structural(current, validator) | cross_rules(current)
        # Re-evaluate cross-field constraints on every proposed snapshot; a new failure is never excused.
        problems = {(p,c) for p,c in problems if (p,c) not in old or not equivalent(get(candidate,p),get(current,p))}
        for p,c in old:
            if c == 'undeclared field' and not equivalent(get(candidate,p),get(current,p)):
                problems.add((p,'preserve undeclared legacy field'))
        for p in (('version',),('profile',)):
            if not equivalent(get(candidate,p),get(current,p)):
                problems.add((p,'cannot change account identity or format'))
        if args.allow:
            paths = [unpointer(p) for p in args.allow]
            for p in changed(current,candidate):
                if not any(p[:len(base)] == base for base in paths):
                    problems.add((p,'change outside the allowed paths'))
    if problems:
        for path, error in sorted(problems)[:50]:
            print(f'{pointer(path) or "(account)"}: {error}', file=sys.stderr)
        if len(problems)>50:
            print(f'{len(problems)-50} further errors omitted', file=sys.stderr)
        return 2
    print('PASS: structure, stable bounds and selected cross-field rules. Verify live catalog and source evidence separately.')
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError) as err:
        print(f'Cannot validate: {err}', file=sys.stderr)
        sys.exit(2)
