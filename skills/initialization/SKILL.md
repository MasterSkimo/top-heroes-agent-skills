---
name: initialization
description: Start a Top Heroes session, connect to an invited save, or guide a new player from one Castle screenshot.
---

# Skill: Initialize Top Heroes Agent Studio

Take the lead in the player's language. Do not begin with a questionnaire, a full inventory, or the advanced Mines & forge example.

1. **Check your tools and the source.** Keep all pairing/API activity on the HTTPS origin of the Studio link supplied by the player. If already paired to this save, read the current snapshot before asking anything. Otherwise, when the starter supplies a current, one-time invitation and you have both a trusted HTTPS tool and private credential storage, use the [shared save protocol](../sync/SKILL.md) to claim it and read the save. Do not echo the invitation, ask for a recovery key or store credentials in the chat. An invitation does not replace the private preview's Cloudflare authorization.
2. **If no API access:** with native browser access, open Studio and read **Start here** and **Studio readback** under **Agent protocol & readback**. Reuse recorded values. If access is blocked or tools cannot store credentials, explain once if relevant, then continue with the best available path. Do not make the player run commands, handle JSON, send an export or troubleshoot your tools.
3. **Start from what is known.** Honor the player's specific request first. If no request and the save contains useful data, give one useful observation and recommend one next goal; use [Goals](../goals/SKILL.md) when needed. If the save is blank or unavailable, ask for just one screenshot: **Town → Castle → information panel**, with the Castle name and its **current** level or Brilliance badge visible. If vision is unavailable, ask for that one current value. Never treat a next-upgrade preview or a Brilliance badge as the exact Castle level. Follow [Screenshot evidence](../evidence/SKILL.md) to record it.
4. **Guide one decision at a time.** When a real choice remains, use a short native choice prompt with 2–3 options if supported, else one plain-text question. Ask only for a fact that changes the next decision. Never invent game data, claim unverified writes, operate the game or spend resources.

If you cannot open any guide, still offer the first Castle step above if you have no data. Do not ask the player to fetch the guides for you.
