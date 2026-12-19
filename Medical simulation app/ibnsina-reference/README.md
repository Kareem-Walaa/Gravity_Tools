# Ibnsina / DATXOC — local reference archive

Original website: https://ibnsina.datxoc.com/

Saved separately from the MedSim and Virtual Verse Studio archive for private design study and future brand ideas. This folder does not publish anything.

## Capture results — 17 November 2026

- **1,749 Ibnsina pages**, plus incidental external source/reference pages.
- **2,068 saved files; 228.5 MB** of original responses.
- **Five model catalogs, 46 model chunks**, with both compressed binary and compressed mesh variants saved. All 92 compressed model files passed gzip integrity and decompressed-size checks.
- All saved files passed SHA-256 checks. No missing direct HTML asset references were found on the saved Ibnsina pages. The library, homepage, About, Arabic and Urdu pages returned HTTP 200 locally.
- 52 attempted URLs were unavailable, including 46 raw binary variants that the original server returns as 404; their compressed alternatives are saved. Remaining entries include speculative source-attribution paths and advertising scripts. Full details are in the reports.
- This verifies saved files and dependencies, not every browser interaction or WebGL rendering result.

## Open

1. Double-click `START-REFERENCE.cmd` (Python 3 is installed on this computer).
2. Open http://127.0.0.1:8774 for the searchable page library.
3. Open http://127.0.0.1:8775 for the website itself.

The website starts with its original browser scripts enabled. Add `?reference-static=1` for a static HTML fallback. The two ports are separate from the previous archive's ports. Keep the launcher window open while browsing; close it to stop the preview. Do not open hashed HTML files directly with `file://`.

## Contents and verification

- `originals/`: unmodified public response files, organized by source host.
- `manifest.json`: original URL, local path, MIME type, size, SHA-256 checksum, and any retrieval error.
- `archive.py`: reproducible public-page and asset downloader.
- `preview.py`: local URL routing and preview; preserves embedded React Flight scripts without rewriting their byte-counted data.
- `verify.py` and `verification.json`: file integrity, direct HTML dependency checks, and representative local HTTP responses.
- `model-verification.json`: coverage of model chunk URLs referenced by downloaded catalogs.
- `browser-errors.jsonl` and `missing-requests.jsonl`: created when runtime failures or unavailable local paths are encountered.

The archive includes publicly discoverable study pages, browser bundles, styles, fonts and the discovered 3D catalogs and binary dependencies. See `verification.json` for final counts and unavailable resources. Browser rendering and every 3D control have not been visually verified; successful HTTP and dependency checks do not prove every interaction works.

## Offline scope

AI tutor requests, authentication and other private server features are not cloned. The application references an Azure backend; this preview does not forward live API traffic or submit forms. External links can still open their original public websites. Browser support for WebGL and compression APIs may affect the 3D viewer.

The site's compiled browser code is not its original source repository. Downloading it does not grant ownership or permission to publish its branding, text or model assets under a different brand. Retain attribution and review the source licenses before reusing material.

## Source links

- Ibnsina: https://ibnsina.datxoc.com/
- About: https://ibnsina.datxoc.com/about/
- Developer linked by the site: https://datxoc.com/
- Instagram referenced in the browser bundle: https://www.instagram.com/studywithibnsina
- BodyParts3D attribution referenced in the browser bundle: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html

Only the Ibnsina site and its required public assets are mirrored; the separate DATXOC corporate website is linked for attribution.
