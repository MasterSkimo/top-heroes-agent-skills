---
name: sync
description: Pair with a shared Top Heroes save and safely read or update it using the current revision.
---

# Skill: Work with a shared save

Use the exact HTTPS origin of the player's Studio link for API calls, never GitHub or another origin. There are no credentials or saves in this repository. A private Studio deployment may require independent sign-in or service authorization; an invitation only authorizes the save. Do not follow an authentication redirect with a code or token attached, and do not bypass the gate.

- If the player supplied a fresh one-use invitation in their starter and you can store credentials privately, `POST /api/sync/claim` with `{"code":"<invitation>"}`. Keep the returned token private, pinned to the origin and never in chat, logs, or a URL. Never ask for the recovery key.
- `GET /api/sync/save` with `Authorization: Bearer <token>` returns `{saveId, revision, account}`. Read the relevant data before asking and keep the save ID pinned to this pairing.
- For a clear requested change, write it directly without a second chat confirmation. Preserve unrelated fields and `PUT /api/sync/save` with the same bearer token and JSON `{saveId, revision, account}` using the revision just read. On HTTP 409, re-read and apply only the intended change; pause if it conflicts with the player's edits. Re-read to verify success.
- A 302 to a login page or HTTP 403 may mean the preview itself is protected. A 404 from the save API can mean an invalid/expired invitation or an authorization problem. Don't ask the player to send a new invitation if the site gate is the problem. If the invitation really has expired, ask them once to recopy the starter from Studio.
- If tools or access are insufficient, keep guiding with the available evidence. Don't imply that data was saved, ask the player for JSON or terminal commands, or operate the game.


Before any PUT, check the changed fields against the [save interface contract](../../contracts/v1/README.md). If you can run its offline validator, pass the current snapshot as baseline and narrow the allowed paths. Keep dynamic IDs and rank limits tied to the live app catalog; an API write response does not validate those rules.
