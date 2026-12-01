# UI spec: study-017 site

Written before the site code. Research object: prediction intervals for a new group of hierarchical data, built by four methods and judged by two numbers each, coverage and width. The open question in this study is one width: Table 1 of Lee, Barber and Willett reports HCP width 4.5582, the released notebook prints 5.4151, and we averaged 42 training draws to see which one an average lands near.

## Audience and job
A statistics professor or student who knows conformal prediction. In under a minute they should see the question, our average with its interval, the two references, and one saved draw. Then they should be able to pick any of the 42 draws, read its four-method row against both references, and export that row with provenance.

## Type pairing
- Charter (macOS system serif; fallback Iowan Old Style, Georgia, serif) for headings and text. A book face suits a page that is mostly a careful argument about one table.
- ui-monospace (SF Mono, Menlo) with tabular figures for widths, seeds and fit coefficients, so 4-decimal columns line up.
- Sizes: 16px base, 1.25 scale (16, 20, 25, 31). Weights 400 and 600 only. No uppercase labels, no letter spacing.

## Palette with contrast
One neutral ramp tinted slightly warm (paper and graphite) and one accent, jade #169c78, used only for the draw ticks, the selected draw and focus. Accent text uses the darker #0b6650. Ratios are checked by `prt contrast` over palette.json; the lowest text pair is 6.30 (secondary text on page, light) and the lowest UI pair is 3.20 (accent on page, light). Dark scheme uses #121618 page, #1a1f22 panels, #5fd8b3 accent text and #2fc39a ticks.

## Spacing
4px grid. Page edge 24px (phone 16px), panel padding 20px, gap inside a group 8 to 12px, between sections 48px. One row height for every table row.

## Layout archetype
First screen: a two-column split at desktop, question and finding on the left, the width ruler on the right with one saved draw marked. Below it, the draw bench: a seed select and step controls above the ruler, the chosen draw's four-method table, and the export. Then disclosures for the paper, the reproduction, the extension, methods and limits, evidence, sources and licenses. Everything stacks to one column under 900px and at 200% text.

## Signature visualisation
The width ruler: one horizontal axis of mean HCP interval width. Each of the 42 training draws is a short jade tick at its mean width over 50 calibration trials. Two labelled posts mark Table 1 (solid) and the released notebook (dashed). A light band shows the 95% interval of the mean of the 42 draws. The selected draw gets a taller tick and its seed label. This is the one measured chart on the page.

## Control states
Native select and buttons, 44px tall. Default: hairline border in the axis grey. Hover: panel tint one step darker. Focus: 3px jade outline with 2px offset. Disabled: secondary text colour, no pointer. Pressed state for the play button is carried by its text (Play or Pause) and `aria-pressed`.

## Motion
User-started, finite stepping through the 42 draws in seed order at 600ms per step, one tick lit at a time; Pause, Reset, and it stops at the last draw. It pauses when the tab is hidden. Under reduced motion the Play button is hidden and Previous and Next do the same job by hand. No entrance animation; colour changes only.

## Copy tone
Plain and exact. Every number carries its denominator or its setting (K=20, N=2, alpha=0.2). Headings name the setting their claim belongs to: the paper's Table 1, the released notebook at seed 1234, or our 42 training draws. No exclamation marks, no hype.

## References and the decision each informed
1. The paper's Table 1 layout (methods as rows, coverage and width as columns): the draw table keeps the same row order and columns so a reader can compare against the PDF directly.
2. Tufte-style rug plots: the ruler shows every draw as a tick instead of a box plot, because 42 points are few enough to show all.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once per screen, no uppercase tracked labels, tabular figures, hairline borders.
4. WCAG 2.2 focus appearance: the 3px outline with offset on every control.
