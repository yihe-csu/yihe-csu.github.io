# Yi He (何熠) — Academic Website

Source and static build for my academic website:

- **English:** https://yihe-csu.github.io/
- **中文版:** https://yihe-csu.github.io/zh.html

## Structure

- `index.html` / `zh.html` — Built bilingual static pages (English & Chinese).
- `data/papers.json`, `data/figures.json`, `data/activities.json` & `data/site.json` — Single-source bilingual data for publications, figures, conference/patent records, recent updates, software, and AI developer tools.
- `source/profile-template.html`, `source/page-shell.html`, `source/studio.css`, `source/studio.js` — Shared editorial Swiss-grid × Studio motion layout, styles, interactive engine, and HTML shell.
- `assets/` — Optimized WebP portraits (Light & Dark), paper figures, activity galleries, manuscript page previews, and versioned build assets (`studio.css`, `studio.js`).
- `scripts/build_profile.py` — Zero-dependency Python build script (`--update-manifest` refreshes `MANIFEST.json`; `--inline` produces self-contained inline output).

## Rebuild locally

```bash
python scripts/build_profile.py --update-manifest
```

## Maintain and publish

Edit publication metadata in `data/papers.json`, recent updates / software / AI tools in
`data/site.json`, academic activities & patents in `data/activities.json`, English layout in
`source/profile-template.html`, and Chinese shell/i18n strings in `scripts/build_profile.py`.
Rebuild both pages before committing. Keep the CoProjNet manuscript status separate from its
released code, tutorials and dataset. Refresh `MANIFEST.json` after source/page changes;
retain local review material in the ignored `_local/` directory. Push the generated pages
with their sources to `yihe-csu/yihe-csu.github.io` for GitHub Pages deployment.
