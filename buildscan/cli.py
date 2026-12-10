"""BuildScan command-line interface."""
import argparse
import logging
import sys
from pathlib import Path

from buildscan.scanner import DrawingScanner


def main():
    parser = argparse.ArgumentParser(
        prog="buildscan",
        description="BuildScan — Extract data from construction drawings (PDF)",
    )
    sub = parser.add_subparsers(dest="command")

    # scan command
    scan_p = sub.add_parser("scan", help="Scan drawings in a folder")
    scan_p.add_argument("path", help="Folder or PDF file to scan")
    scan_p.add_argument("-o", "--output", help="Output Excel file path")
    scan_p.add_argument("--json", help="Output JSON file path")
    scan_p.add_argument("-v", "--verbose", action="store_true")

    # info command
    info_p = sub.add_parser("info", help="Show info about a single drawing")
    info_p.add_argument("path", help="PDF file to inspect")
    info_p.add_argument("-v", "--verbose", action="store_true")

    # serve command (Streamlit UI)
    serve_p = sub.add_parser("serve", help="Launch web UI")
    serve_p.add_argument("-p", "--port", type=int, default=8501)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    # Setup logging
    level = logging.DEBUG if getattr(args, "verbose", False) else logging.INFO
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s")

    scanner = DrawingScanner()

    if args.command == "scan":
        path = Path(args.path)
        if path.is_file():
            result = scanner.scan_file(path)
            _print_scan_result(result)
        elif path.is_dir():
            output_excel = args.output or str(path / "buildscan_results.xlsx")
            out = scanner.scan_and_export(path, output_excel=output_excel,
                                          output_json=args.json)
            print(f"Scanned {out['drawings_scanned']} drawings")
            for k, v in out.get("files", {}).items():
                print(f"  {k}: {v}")
        else:
            print(f"Error: {path} not found")
            sys.exit(1)

    elif args.command == "info":
        result = scanner.scan_file(args.path)
        _print_scan_result(result, verbose=True)

    elif args.command == "serve":
        import subprocess
        ui_path = Path(__file__).parent / "ui" / "app.py"
        subprocess.run(["streamlit", "run", str(ui_path),
                       "--server.port", str(args.port)])


def _print_scan_result(result: dict, verbose: bool = False):
    dd = result.get("drawing_data")
    tb = result.get("title_block", {})
    sc = result.get("scale", {})

    if dd:
        print(f"\n{'='*60}")
        print(f"  File: {dd.filename}")
        print(f"  Blocks: {dd.total_blocks}  Pages: {dd.page_count}")

    print(f"  Drawing: {tb.get('drawing_number','-')}  Rev: {tb.get('revision','-')}")
    print(f"  Scale: {tb.get('scale','-')}  Paper: {sc.get('paper_size','-')}")
    print(f"  Architect: {tb.get('architect','-')}  Status: {tb.get('status','-')}")

    levels = result.get("levels", [])
    if levels:
        print(f"  Levels ({len(levels)}):")
        for lv in levels[:8]:
            print(f"    {lv['full_name']}: +{lv['value_raw']}")

    sizes = result.get("sizes", [])
    if sizes:
        print(f"  Sizes ({len(sizes)}): {', '.join(s['text'] for s in sizes[:8])}")

    rooms = result.get("rooms", [])
    if rooms:
        print(f"  Rooms ({len(rooms)}): {', '.join(r['ref']+' '+r['name'] for r in rooms[:6])}")

    joinery = result.get("joinery", [])
    if joinery:
        print(f"  Joinery: {', '.join(j['ref'] for j in joinery[:8])}")

    print(f"  px/mm @72dpi: {sc.get('px_per_mm_at_72dpi', '-')}")
    print(f"  px/mm @200dpi: {sc.get('px_per_mm_at_200dpi', '-')}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
