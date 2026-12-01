# Site for study-017

Static site for the hierarchical conformal prediction study. `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `npm run check` compares dist/data.json back to claims.json and a fresh projection of results/extension/draws.json. `python3 website/tools/check_export.py <file>`, run from the package folder, checks a draw report exported from the page.

Set `SITE_BASE` to serve under a sub-path. Design notes are in UI-SPEC.md; the visual review is in UNSLOP_REVIEW.md.
