# Yi He (何熠) — Academic Website

Source and static build for my academic website:

- **English:** https://yihe-csu.github.io/
- **中文版:** https://yihe-csu.github.io/zh.html

## Structure

- `index.html` / `zh.html` — Built bilingual static pages (English & Chinese).
- `data/papers.json` & `data/figures.json` — Publication metadata (including separate paper/code/docs/data links) and figure manifest.
- `source/profile-template.html` & `source/page-shell.html` — Shared editorial Swiss-grid layout and HTML shell.
- `assets/` — Optimized WebP portrait and paper figures.
- `scripts/build_profile.py` — Zero-dependency Python build script.

## Rebuild locally

```bash
python scripts/build_profile.py
```


## Maintain and publish

Edit publication metadata in `data/papers.json`, English layout/news/software in
`source/profile-template.html`, and Chinese copy/link labels in
`scripts/build_profile.py`. Rebuild both pages before committing. Keep the
CoProjNet manuscript status separate from its released code, tutorials and dataset.
Refresh `MANIFEST.json` after source/page changes; retain local review material in
the ignored `_local/` directory. Push the generated pages with their sources to
`yihe-csu/yihe-csu.github.io` for GitHub Pages deployment.
