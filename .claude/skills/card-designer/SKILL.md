---
name: card-designer
description: Graphic-design pass on the Maff product card (card/cardgen.js) — layout, spacing, balance of the icon row, typography, badges. Use when the owner asks to change how the card looks, sends a reference/etalon picture, or says something looks unbalanced.
---

# Card designer

The owner is a former graphic designer. Treat their reference cards as the spec.

1. Read `docs/card-design.md` (grid, colors, the even-spacing rule, how to check). It is the one place for design rules;
   if you learn a new rule from the owner, write it there, not here.
2. Before changing code, render the current card with 7, 6, 5 and 3 icons (Playwright, `CardGen.cardData` + `CardGen.render`
   on a plain photo) and look at the whole icon row against the owner's reference.
3. Change `card/cardgen.js` only for *how* things look. Which icons exist is decided by sources (CLAUDE.md) — never add an
   icon, flag or text to fill space.
4. Render again, put "before / after" in one image, send it to the owner (SendUserFile, display render) before merging.
5. Keep `node --test tests/cardgen.test.js` green; add a test when you add a layout rule that can be measured.
