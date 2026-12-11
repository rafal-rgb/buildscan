# BuildScan — Construction Drawing Intelligence

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL%203.0-blue.svg)](LICENSE-AGPL)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-green.svg)](https://python.org)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**Free, open-source tool that reads construction drawings and extracts structured data — locally, instantly, with zero cloud costs.**

> *Built for builders, by a builder.*

## The Problem

You receive 200 PDF drawings from the architect. You need room names, dimensions, levels, door schedules, wall finishes, FCU sizes. Today you open each one and type numbers into a spreadsheet. **BuildScan does it in seconds.**

## Demo

```
$ buildscan scan samples/48_Oakwood_Gardens/

Scanning 6 drawings...
  2601_100B: 42 blk | 1:50 A3 | Studio Nova LLP | FOR CONSTRUCTION
  2601_101A: 38 blk | 1:50 A3 | Studio Nova LLP | FOR TENDER
  2601_102A: 28 blk | 1:50 A3 | Studio Nova LLP | FOR TENDER
  2601_300A: 32 blk | 1:50 A2 | Studio Nova LLP | FOR TENDER
  2601_948A: 28 blk | 1:20 A3 | Studio Nova LLP | FOR TENDER
  2601_M_202: 45 blk | 1:50 A3 | Greenfield Engineering | FOR CONSTRUCTION

Extracted: 9 rooms, 6 doors, 5 windows, 4 joinery, 8 levels, 3 FCU sizes
Exported: Drawing_Register.xlsx
```

## Quick Start

```bash
git clone https://github.com/rafal-rgb/buildscan.git
cd buildscan
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

# Scan a folder of drawings
buildscan scan samples/48_Oakwood_Gardens/ -o results.xlsx

# Launch the web UI
./start.sh    # opens http://localhost:8501
```

## What It Extracts

| Data | Example | Source |
|------|---------|--------|
| **Drawing number** | 2601_948A | Title block |
| **Revision** | A, B, C0, C1 | Title block |
| **Scale** | 1:20 @ A3 | Title block + page size |
| **Architect** | Studio Nova LLP | Title block |
| **Rooms** | R1.01 Master Bedroom | Annotations |
| **Levels** | FCL +83,100 / FFL +80,350 | Level markers |
| **Sizes** | 1200×94, 250×900×620 | Dimension text |
| **Doors / Windows** | D1.01, W1.01 | References |
| **Joinery** | J1.01, J1.02 | References |
| **Wall finishes** | WF05, WF06 | Codes |
| **Specifications** | RAL 9001, 60min fire rated | Spec text |
| **px per mm** | 1.42 @72dpi | Calculated from scale |

## Features (29 modules)

### Core Extraction
- 📄 PDF text extraction (PyMuPDF) — 📷 OCR for scans (EasyOCR) — 📁 DXF/DWG support (ezdxf)
- 🏗️ Title block parser — 📐 Dimensions & levels — 🏠 Rooms, doors, windows, joinery
- 📋 Specification parser (materials, RAL, fire/acoustic/U-values) — 📏 Scale reader (px↔mm)

### Tools
- 🔄 Revision compare — 🔍 Search across drawings — 📋 Material list — 💰 Cost estimate (UK rates)
- 📐 Measurement tool — ✅ Confidence scoring — 🏛️ UK Building Regs checker — 🔖 QR codes

### Contractor Tools
- 📒 Drawing register (auto-generate + gap detection) — 🔔 Revision alerts (folder monitoring)
- 💷 Valuation helper (completion %, retention) — ✅ Snagging checklists (per room, Excel export)
- 📧 Email↔Drawing linker (transmittal audit trail)

### Integration
- 🤖 MCP server (11 tools for AI agents) — 🌐 Streamlit web UI — ⌨️ CLI — 📊 Excel + JSON export
- ✏️ PDF annotator (overlay dimensions on drawings)

## For AI Agents (MCP)

```bash
python -m buildscan.mcp_server
```

11 tools: `scan_file`, `scan_folder`, `search`, `get_levels`, `get_rooms`, `get_sizes`, `materials`, `cost_estimate`, `compare_revisions`, `measure`, `export_excel`

## Sample Drawings

`samples/48_Oakwood_Gardens/` — fictional 3-storey London residential project. Safe for demos and CI.

## License

**Dual Licensed:**
- 🟢 **Open Source** — AGPL-3.0 (free for personal/educational/open-source use)
- 🔵 **Commercial** — Proprietary license for SaaS, OEM, closed-source (contact rafal@techbuildltd.com)

"BuildScan" is a trademark of Techbuild Construction Ltd (UK Company No. 07073898).

See [LICENSE](LICENSE), [LICENSE-AGPL](LICENSE-AGPL), [LICENSE-COMMERCIAL](LICENSE-COMMERCIAL) and [NOTICE](NOTICE).

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md).

## Author

**Rafal Kozak** — Techbuild Construction Ltd, London, UK
- 🌐 www.TechbuildLtd.com
- 📧 rafal@techbuildltd.com
- 🐙 github.com/rafal-rgb

---

*Built for builders, by a builder.*
