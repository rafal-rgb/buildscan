# BuildScan — Competitive Analysis & Missing Features
Updated: December 2026

## Direct Open-Source Competitors

| Project | Stars | What it does | License | Our gap |
|---------|-------|-------------|---------|---------|
| **OpenTakeoff** (Kentucky-ai) | 1,100 | PDF takeoff + MCP for AI agents, browser-based, 53 MCP tools | AGPL-3.0 | We lack: interactive canvas measurement, MCP server, symbol counting |
| **pdf2takeoff** (ajflow) | 18 | Browser takeoff: set scale, measure, auto-count symbols, Bluebeam export | Apache-2.0 | We lack: interactive browser measurement, DXF support, Bluebeam markup export |
| **ConstructDrawingAI** (A-SHOJAEI) | — | 5-layer pipeline: ingest→perception→grounding→engines→agent. YOLO detection | PolyForm NC | We lack: ML symbol detection, IFC export, MasterFormat codes, agent Q&A |
| **roomgraph** (aec-platform) | — | Vector PDF → rooms + adjacency graph + GeoJSON + IFC. Zero deps | — | We lack: room polygon extraction, adjacency graphs, GeoJSON/IFC export |
| **OpenDraft** (Hydrada) | — | Bluebeam Revu alternative: PDF markup, measurement, takeoff, OCR | — | We lack: interactive PDF markup UI, page management, Bluebeam import |
| **draw2cad** (blyfoten) | — | Scan/PDF → clean scaled DXF/DWG, AI agent (Claude) for correction | — | We lack: DXF/DWG export, AI agent loop, Swedish/international standards |
| **open-pdf-studio** (OpenAEC) | 1,500 | Full PDF editor for drawings: markup, measuring, CAD import. Cross-platform | — | We lack: native desktop app (Rust/Tauri), CAD import, Android support |
| **OpenConstructionERP** | — | Full ERP: BOQ, PDF/CAD/BIM takeoff, AI cost matching | — | We lack: ERP integration, BIM/IFC takeoff |

## Commercial Competitors (SaaS)

| Product | Price | What it does | Our advantage |
|---------|-------|-------------|---------------|
| **Bluebeam Revu** | $260-590/yr/user | PDF markup, measurement, Studio collaboration | We're FREE + local |
| **Procore** | Custom ($$$$) | Full PM platform, OCR auto-organize, revision detection | We're FREE + no vendor lock |
| **Autodesk Forma** | Custom ($$$) | BIM, drawing management, field access | We're lightweight + offline |
| **BuildCheck** | Custom | AI drawing review + human verification, 2D PDF analysis | We could add rule checks |
| **Helonic** | Custom | AI drawing analysis, error detection | We're open source |
| **Fieldwire** | $39/user/mo | Field task management + drawings | We focus on extraction |
| **Cortex** | $65/user/mo | AI drawing automation | We're open source |

## Missing Features in BuildScan (Priority Order)

### CRITICAL — Must have for v0.2.0
1. **Interactive canvas measurement** — Click two points on PDF, get real-world mm
   - OpenTakeoff, pdf2takeoff, Bluebeam all have this
   - Streamlit can't do this natively — need JS canvas (Fabric.js or Konva.js)
   
2. **DXF/DWG support** — Read AutoCAD files, not just PDF
   - draw2cad, ConstructDrawingAI support this
   - Library: ezdxf (Python, free)
   
3. **MCP server** — Let AI agents (Hermes, Claude) drive BuildScan as a tool
   - OpenTakeoff has 53 MCP tools
   - This is the future: AI agents using BuildScan automatically

### HIGH — Competitive advantage
4. **Room polygon extraction** — Detect room boundaries as polygons with areas
   - roomgraph does this beautifully
   - We only extract room NAMES, not their geometry
   
5. **Symbol detection (ML)** — YOLO model to find doors, windows, electrical symbols
   - ConstructDrawingAI, ArchVision use YOLOv8
   - Training data needed from real UK drawings

6. **Bluebeam markup compatibility** — Import/export .bfx markup files
   - pdf2takeoff already exports Bluebeam-compatible markups
   - Many UK contractors use Bluebeam

7. **IFC/BIM export** — Export extracted data as IFC for BIM coordination
   - roomgraph exports rough IFC
   - Bridges the 2D→3D gap

### MEDIUM — Market expansion
8. **Mobile app / PWA** — Use on site with phone/tablet
   - Every commercial competitor has mobile
   - PWA wrapping Streamlit is possible

9. **Multi-language OCR** — Polish, German, French, Arabic
   - EasyOCR supports 80+ languages already
   - Just need to enable and test

10. **Confidence scoring** — Flag uncertain extractions for manual review
    - floorplan-pdf-extractor does this well
    - Critical for professional trust

11. **Specification parsing** — Read NBS/specs alongside drawings
    - No competitor does this well
    - Huge value: drawings + specs = complete picture

12. **Schedule integration** — Link extracted rooms/quantities to programme
    - Connect to MS Project, Primavera, or simple Gantt
    - Unique selling point for contractors

### LOW — Nice to have
13. **3D visualization** — Simple 3D model from floor plan polygons
14. **Automated RFI generation** — Detect missing info, draft RFI
15. **Carbon/sustainability calc** — From material quantities to embodied carbon
16. **UK Building Regs checker** — Flag potential compliance issues

## Key Lessons from Competitors

1. **OpenTakeoff is the biggest threat** — 1,100 stars, MCP-native, actively developed
   → We should integrate with it, not compete head-on

2. **Browser-based tools win adoption** — pdf2takeoff, OpenTakeoff, OpenDraft all browser-first
   → Our Streamlit UI is OK for MVP but needs upgrade to proper JS canvas

3. **AI agent integration (MCP) is the future** — 3 of top 5 tools have MCP servers
   → BuildScan MCP server should be priority for v0.2.0

4. **Nobody does UK-specific parsing well** — Room refs (R0.01), wall finishes (WF29), UK levels
   → This is our niche. Double down on UK construction vocabulary

5. **Dual license (AGPL + Commercial) is standard** — OpenTakeoff, PyMuPDF both AGPL
   → Our licensing is correct

## Recommended Roadmap Update

### v0.2.0 (January 2027)
- [ ] MCP server (let AI agents use BuildScan)
- [ ] Interactive measurement canvas (JS-based)
- [ ] DXF/DWG support (ezdxf)
- [ ] Confidence scoring on all extractions

### v0.3.0 (February 2027)
- [ ] Room polygon extraction (vector path analysis)
- [ ] Bluebeam markup import/export
- [ ] Mobile PWA wrapper
- [ ] Multi-language OCR

### v0.4.0 (March 2027)
- [ ] YOLO symbol detection (trained on UK drawings)
- [ ] IFC export
- [ ] Specification parsing
- [ ] UK Building Regs basic checker

### v1.0.0 (Q2 2027)
- [ ] Full production release
- [ ] Proper JS frontend (React/Svelte, not Streamlit)
- [ ] Desktop app (Tauri/Electron)
- [ ] Enterprise features (team accounts, cloud sync)
