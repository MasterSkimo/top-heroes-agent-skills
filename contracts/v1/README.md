# Top Heroes V3 Save Contract 1.0

This contract describes the V3 **version 1 account snapshot**. It is not a player questionnaire. Read only the rules for the fields you need to change.

| Need | Open |
| --- | --- |
| Exact keys, nested types, enums, required fields and stable bounds | [Account JSON Schema (Draft 7)](account.schema.json) |
| Account, Castle, buildings, tech, inventory, heroes, queues, relics and Behemoths | [Progression rules](progression.md) |
| Pets, gear, cosmetics, skins, decorations, guild bonuses, villagers and production | [Collection rules](collections.md) |
| Goals, programs and priorities | [Goal rules](goals.md) |
| Check a proposed save without making an API call | [Validator](validate.py) |

## Before writing

1. Read the current save and keep its save ID and revision. Apply only the changes the player asked for. Keep unrelated values and all unchanged legacy extensions.
2. Check exact field type, units, meaning of zero/unknown and the allowed IDs, ranks and prerequisites in the current app. A schema-valid ID need not exist in the game. If you cannot check a dynamic ID or bound, leave that change out and ask only if the missing fact matters.
3. Validate the candidate locally when you have execution tools. Checking the schema does not send anything to the app:

   ```sh
   # With Python 3 and the jsonschema package:
   python3 validate.py candidate.json --baseline current.json
   # Optionally enforce the exact intended paths as well:
   python3 validate.py candidate.json --baseline current.json --allow /buildings/117 --allow /castleBrilliance
   ```

   Paths are JSON Pointers. The validator checks the generated schema and selected cross-field rules. It rejects new errors, edits to undeclared legacy fields, and unauthorized paths if supplied. It does **not** resolve the live game catalog or prove that values came from the player's evidence. No network, tokens, or save contents are included in output.
4. Save once, with the original revision, then read the result. A conflict is a reason to re-read, not to retry an old snapshot with a newer revision. Never ask the player to use JSON or run the validator.

## Boundaries

- The schema describes the canonical structure; older imports may contain extra fields or values the app would repair. Preserve these unchanged, never create new ones. Use the same canonical representation and UI/catalog rules for new writes.
- Units vary: ordinary percentage inputs are percentage points, explicitly named `*Bps` and some guild readings use basis points, and some values such as gear refine progress use their own scale. Don't convert because a number looks small.
- `reported` means the player said it, `observed` means directly evidenced, `estimated` is not confirmed, and `unknown` is null, not zero. An unentered value displayed as 0 or a preview is not evidence.
- The deployed shared-save Worker currently guards account access, payload shape, size and revisions. It does **not** run this validator or expose a general field-patch endpoint. [Synchronization](../../skills/sync/SKILL.md) documents the live API. Keep owner recovery keys and tokens outside the account body and this repo.

The structural schema is generated from the V3 TypeScript `AccountState` (including referenced types) and tightened with stable app rules. Revisit the contract when types, normalization or catalog semantics change, rather than copying catalog tables into the public repo.
