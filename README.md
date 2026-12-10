# BuildScan — Construction Drawing Intelligence

**Free, open-source tool for automated reading of construction drawings.**

Extract dimensions, room names, levels, title block data, and specifications from PDF drawings and site photos — locally, with zero cloud costs.

## For Who

- **Contractors** — quickly extract data for pricing and scheduling
- **Quantity Surveyors** — automated takeoff from drawings
- **Project Managers** — catalog and search across drawing sets
- **Subcontractors** — find the specs you need without reading 200 pages

## Features (MVP)

- 📄 **PDF text extraction** — vector PDFs read instantly via PyMuPDF
- 📷 **OCR from scans/photos** — Tesseract + OpenCV preprocessing
- 🏗️ **Title block parser** — drawing number, revision, scale, architect, date
- 📐 **Dimension extractor** — lengths, widths, heights, levels (FCL/FFL)
- 🏠 **Room recognizer** — room names, references, floor assignments
- 📊 **Excel/JSON export** — structured data ready for your workflow
- 🌐 **Web UI** — drag & drop in your browser (Streamlit)
- 🔒 **100% local** — drawings never leave your computer

## Quick Start

```bash
pip install buildscan
buildscan serve          # opens web UI at localhost:8501
buildscan scan folder/   # CLI batch processing
```

## Architecture

```
buildscan/
├── extractors/          # PDF text, OCR, image preprocessing
│   ├── pdf_extractor.py
│   ├── ocr_extractor.py
│   └── image_preprocessor.py
├── parsers/             # Domain-specific parsing
│   ├── title_block.py
│   ├── dimensions.py
│   ├── rooms.py
│   ├── levels.py
│   └── schedules.py
├── exporters/           # Output formats
│   ├── excel_export.py
│   └── json_export.py
├── ui/                  # Web interface
│   └── app.py
└── cli.py               # Command-line interface
```

## Tech Stack

| Component | Library | Cost |
|-----------|---------|------|
| PDF reading | PyMuPDF | Free |
| OCR | Tesseract + EasyOCR | Free |
| Image processing | OpenCV + Pillow | Free |
| Pattern matching | regex + spaCy | Free |
| Web UI | Streamlit | Free |
| Export | openpyxl | Free |

## Development Roadmap

- [x] Day 1: Project structure + PDF text extraction
- [ ] Day 2: OCR module + image preprocessing
- [ ] Day 3: Title block parser
- [ ] Day 4: Dimension & level extractor
- [ ] Day 5: Room name recognizer
- [ ] Day 6: Excel/JSON export
- [ ] Day 7: Web UI (Streamlit)
- [ ] Day 8: Testing with real drawings
- [ ] Day 9: Fixes + packaging
- [ ] Day 10: Documentation + GitHub publish

## License

**Dual Licensed:**
- 🟢 **Open Source** — AGPL-3.0 (free for personal/educational/open-source use)
- 🔵 **Commercial** — Proprietary license for SaaS, OEM, closed-source (contact rafal@techbuildltd.com)

"BuildScan" is a trademark of Techbuild Construction Ltd (UK Company No. 07073898).

See [LICENSE](LICENSE), [LICENSE-AGPL](LICENSE-AGPL), [LICENSE-COMMERCIAL](LICENSE-COMMERCIAL) and [NOTICE](NOTICE).

## Author

**Rafal Kozak** — Techbuild Construction Ltd, London, UK
- 🌐 www.TechbuildLtd.com
- 📧 rafal@techbuildltd.com
- 🐙 github.com/rafal-rgb

---

*Built for builders, by a builder.*
