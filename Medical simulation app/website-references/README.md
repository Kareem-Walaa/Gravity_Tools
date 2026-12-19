# Virtual Verse Studio + MedSim reference archive

Captured locally on 17 November 2026 for design reference and later brand ideation.

## Capture results

- 116 public Studio pages and 372 public MedSim pages: 488 target-site pages in total.
- 2,777 saved resources, 365.6 MB (348.7 MiB), including styles, browser scripts, fonts, images, video and six GLB model files.
- All saved files passed SHA-256 integrity verification. Six representative local page responses returned HTTP 200. No missing direct HTML asset references were found on the saved target-site pages, including `srcset` references.
- 55 attempted resource URLs were unavailable; these include speculative paths extracted from JavaScript and third-party documentation requests. They are retained in `verification.json`. Dynamically generated requests and animations have not been exhaustively verified.
- A few incidental third-party dependency documentation pages/assets are also included; these are not counted in the 488 target-site pages.

See `SOURCE-LINKS.md` for the original domains, linked social accounts, app-store links and GitHub/source-code caveats.

## Open the saved websites

The preview now defaults to **saved design reference mode**. It preserves the downloaded HTML and styling without booting the original Next/React application, which can show an error when its live services are unavailable. Script-driven animations, menus and other app interactions are disabled in this mode. A banner offers experimental interactive mode. This is a display workaround; it does not restore the original backend. The generated English, Arabic and Studio reference HTML was checked, but this change has not been visually verified in a browser.

If the preview was already running when this update was made, close its server window, run `START-REFERENCE.cmd` again, and refresh the browser with Ctrl+F5.

1. Double-click `START-REFERENCE.cmd` (Python 3 is required).
2. Open http://127.0.0.1:8764 in your browser.
3. Choose Virtual Verse Studio, MedSim English, or MedSim Arabic. Use the searchable page index for the rest of the collection.
4. Close the server window when finished.

Alternatively, run `python preview.py` from this folder. The archive uses local ports 8764, 8765 and 8766. Opening the saved HTML files directly with `file://` will not resolve their original root-relative assets; use the launcher.

## What this contains

- Original HTTP response files from the two public sites, stored under `originals/virtualverse.studio/` and `originals/medsim.virtualverse.studio/`.
- Downloadable linked stylesheets, browser JavaScript, images, fonts, media and discovered model assets. External files are stored under their source hostname.
- Public pages discovered from both sitemaps and links, including bilingual MedSim pages.
- `manifest.json`, which maps every requested URL to its file, content type, byte count and SHA-256 checksum, or its download error.
- A local preview server that maps original URLs to these saved resources. Original response files are not modified; preview adjustments are applied when serving them.
- `DESIGN-NOTES.md` for later ideation and `verification.json` for the capture and dependency checks.

## Scope and limitations

This is a public reference mirror, not the original private source repositories or a fully functioning copy of their business services. Their original brands, text and assets remain identifiable as reference material; inclusion here does not grant reuse rights for a public branded product.

Authentication, private school dashboards, paid-only content, AI patient conversations, payment processing and server-side form handling are not cloned. The archiver does not log in or submit forms. The preview blocks form submissions and outbound API calls rather than sending them to the original companies. External social/store links still point to their public destinations. Embedded third-party video players may require an internet connection.

The public browser bundles are compiled JavaScript, not the developers' original React/Unity project files. Some interaction may depend on live server responses, runtime-generated asset names, unavailable files or a remote platform; such behavior may not work offline. The per-file error entries and verification report document capture gaps. No visual browser QA was possible in the execution environment; server responses, saved-file checksums and discoverable asset references were checked instead. A successful capture is not a claim that every 3D animation has been visually verified.

## Reproducibility

`archive.py` uses unauthenticated GET requests only, follows public page links on the two specified domains, and downloads linked file assets. It avoids account, checkout, admin and API routes. It uses six concurrent downloads, a 200 MiB per-file limit and a 6,000-resource crawl guard. Failures are recorded rather than bypassed. Existing script, stylesheet and structured-data files are re-scanned for references on subsequent runs, without downloading them again.

Run `python archive.py` only if you intentionally want to extend/update the snapshot; it requires internet access. Run `python verify.py` to regenerate the local validation report. Nothing is deployed or published by these scripts.

## Original websites

- https://virtualverse.studio/
- https://medsim.virtualverse.studio/en
- https://medsim.virtualverse.studio/ar

Use `manifest.json` to recover the exact original source URL of any stored file.
