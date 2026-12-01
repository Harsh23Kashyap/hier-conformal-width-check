# Unslop review

Checklist: the signs list in unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: qa/screenshots/desktop-home.png, phone-text-250.png (too tall to read at display scale, so judged by the QA checks), and the top 2400px of tablet-text-200.png. Three screenshots opened in total.

## Direction
- Product: a check of one published interval width, with a bench for inspecting each of 42 training draws.
- Character: exact, quiet, bookish.
- World: a statistics paper and its table; paper white, graphite ink.
- Moment: the width ruler, the only place the jade accent appears in quantity.
- Signature: the two reference posts (solid for Table 1, dashed for the notebook) used in the chart and repeated in the legend.

## Signs found and fixed
- Copy, hyphenation: claim paragraphs broke words with automatic hyphens ("inter-val", "re-leased") on desktop. Fixed by `hyphens: manual` on paragraphs.
- Components, table: the "Width, notebook" column was clipped at the right edge of the bench on desktop. Fixed by giving the bench more of the first-screen width and tighter cell padding.
- Components, table caption: at 200% text the caption sat inside the scroll region and was cut off. Removed; the region's accessible name now carries the seed and trial count, and the summary line above the table says the same in text.
- Spacing, phone at 250%: the seed select and the heading pushed the page 4 to 11px wider than the viewport. Fixed with a capped select width and a smaller phone heading.
- Layout shift: the footer jumped when the data loaded (CLS 0.21 mobile, 0.14 desktop in the first run). Fixed by reserving the main column height; both runs now report 0.

## Signs checked and not present
No gradients, glows, blobs or glass; one accent; no uppercase tracked labels; tabular figures in one 4-decimal format; no emoji or icons; no badges or pills; no hype or exclamation marks; no entrance animation, and the only motion is the user-started stepping through draws.

## Kept on purpose
Headings use weight 600 (rendered with Charter's bold) rather than 400 to 500, because Charter ships only regular and bold and a regular heading did not separate from body text at this size.
