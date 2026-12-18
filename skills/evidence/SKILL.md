---
name: evidence
description: Read and review game screenshots and record confirmed Castle, Brilliance, mine and Forge evidence.
---

# Skill: Collect and verify screenshot evidence

Use this when an unrecorded game value changes the next decision. First check the shared save or **Studio readback** under **Agent protocol & readback**; skip any value already confirmed. Ask for one screenshot, cropped to the current panel without player names or chat.

- **Castle:** Ask for Town → Castle → information panel, with the Castle name and its **current** level or Brilliance badge. For an exact level, preserve the visible heading and level label (join adjacent lines only if part of the same header). Do not use the next upgrade, a bare number, or the Brilliance Institute.
- **Brilliance:** Record the current badge separately; never map Brilliance V to Castle Lv. 5 or assume Lv. 65. Studio derives minimum 65 and possible range 65–69 from V alone. Ask for the exact level only if it affects the next decision.
- **Mines:** Read the name and current level: Enhance Rune Mine = 141; Raw Ore Mine = 154. Use level zero only if the player confirms the building is not built.
- **Forge:** Identify the set, piece and exact current value and quality of each line to record. A set or piece badge does not prove a line's quality or native progress. Use the Studio screenshot prompt for IDs and field shapes.

With browser access: **Open assistant draft** → **Browser assistant input** → **Evidence JSON** → **Review evidence**. Submit only supported, unambiguous readings in a version 1 envelope. Example only: `{"version":1,"readings":[{"kind":"castle-brilliance","tier":5,"label":"Brillance V"}]}`. Open the before/after review, explain the proposed changes, wait for the player to approve them, then apply only the approved rows and check the receipt.

Without image reading, ask the player for the one current value. Without DOM/API access, link to Studio and point to **Open assistant draft** and the appropriate manual form when available; never make the player construct JSON. Leave unclear values unrecorded and ask for a tighter crop only if needed.
