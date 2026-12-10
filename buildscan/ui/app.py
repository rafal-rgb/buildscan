"""BuildScan Web UI — Streamlit app for scanning construction drawings."""
import streamlit as st
import os
import sys
import tempfile
from pathlib import Path

# Fix imports for local dev
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from buildscan.scanner import DrawingScanner
from buildscan.exporters.excel_export import ExcelExporter
from buildscan.exporters.json_export import JSONExporter

st.set_page_config(
    page_title="BuildScan — Construction Drawing Intelligence",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; margin-bottom: 0; }
    .sub-header { font-size: 1rem; color: #888; margin-top: -10px; }
    .metric-card { background: #f8f9fa; border-radius: 8px; padding: 15px; border-left: 4px solid #1f4e79; }
    .stDataFrame { font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)


def main():
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/blueprint.png", width=60)
        st.markdown("## BuildScan")
        st.markdown("*Construction Drawing Intelligence*")
        st.divider()
        
        scan_mode = st.radio("Mode", ["📄 Upload Files", "📁 Scan Folder"], index=0)
        st.divider()
        st.markdown("**Export**")
        export_excel = st.checkbox("Excel (.xlsx)", value=True)
        export_json = st.checkbox("JSON (.json)", value=False)
        st.divider()
        st.caption("v0.1.0 · 100% Local · Zero Cloud Cost")
        st.caption("© Techbuild Construction Ltd")

    # Main area
    st.markdown('<p class="main-header">🏗️ BuildScan</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Extract data from construction drawings — instantly, locally, free</p>', unsafe_allow_html=True)
    st.divider()

    scanner = DrawingScanner()
    results = []

    if scan_mode == "📄 Upload Files":
        uploaded = st.file_uploader(
            "Drop PDF drawings here",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload one or more PDF construction drawings"
        )

        if uploaded:
            with st.spinner(f"Scanning {len(uploaded)} drawings..."):
                progress = st.progress(0)
                for i, f in enumerate(uploaded):
                    # Save to temp
                    tmp = Path(tempfile.mkdtemp()) / f.name
                    tmp.write_bytes(f.read())
                    try:
                        r = scanner.scan_file(tmp)
                        results.append(r)
                    except Exception as e:
                        st.warning(f"Failed: {f.name} — {e}")
                    progress.progress((i + 1) / len(uploaded))
                progress.empty()

    else:  # Scan Folder
        folder = st.text_input("Folder path", placeholder="/Users/you/Documents/Project_Drawings")
        if folder and st.button("🔍 Scan Folder", type="primary"):
            if os.path.isdir(folder):
                with st.spinner("Scanning..."):
                    results = scanner.scan_folder(folder)
            else:
                st.error(f"Folder not found: {folder}")

    # Display results
    if results:
        st.divider()
        
        # Summary metrics
        valid = [r for r in results if r.get("drawing_data")]
        total_blocks = sum(r["drawing_data"].total_blocks for r in valid)
        total_levels = sum(len(r.get("levels", [])) for r in valid)
        total_sizes = sum(len(r.get("sizes", [])) for r in valid)
        total_rooms = sum(len(r.get("rooms", [])) for r in valid)

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Drawings", len(valid))
        c2.metric("Text Blocks", total_blocks)
        c3.metric("Levels Found", total_levels)
        c4.metric("Sizes Found", total_sizes)
        c5.metric("Rooms Found", total_rooms)

        # Tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs(
            ["📋 Drawing Index", "📐 Levels", "📏 Sizes", "🏠 Rooms", "🔧 Elements"]
        )

        with tab1:
            rows = []
            for r in valid:
                dd = r["drawing_data"]
                tb = r.get("title_block", {})
                sc = r.get("scale", {})
                rows.append({
                    "Filename": dd.filename,
                    "Drawing No.": tb.get("drawing_number", ""),
                    "Rev": tb.get("revision", ""),
                    "Title": tb.get("title", ""),
                    "Scale": tb.get("scale", ""),
                    "Paper": sc.get("paper_size", ""),
                    "Architect": tb.get("architect", ""),
                    "Status": tb.get("status", ""),
                    "Blocks": dd.total_blocks,
                    "px/mm": sc.get("px_per_mm_at_200dpi", ""),
                })
            if rows:
                st.dataframe(rows, use_container_width=True, hide_index=True)

        with tab2:
            level_rows = []
            for r in valid:
                fname = r["drawing_data"].filename
                for lv in r.get("levels", []):
                    level_rows.append({
                        "Drawing": fname,
                        "Type": lv["type"],
                        "Name": lv["full_name"],
                        "Value": f"+{lv['value_raw']}",
                        "mm": lv["value_mm"],
                    })
            if level_rows:
                st.dataframe(level_rows, use_container_width=True, hide_index=True)
            else:
                st.info("No levels detected in these drawings.")

        with tab3:
            size_rows = []
            for r in valid:
                fname = r["drawing_data"].filename
                for s in r.get("sizes", []):
                    size_rows.append({
                        "Drawing": fname,
                        "Size": s["text"],
                        "W": s["width"],
                        "H": s["height"],
                        "D": s.get("depth", ""),
                        "Context": s["context"][:60],
                    })
            if size_rows:
                st.dataframe(size_rows, use_container_width=True, hide_index=True)
            else:
                st.info("No sizes detected.")

        with tab4:
            room_rows = []
            for r in valid:
                fname = r["drawing_data"].filename
                for rm in r.get("rooms", []):
                    room_rows.append({
                        "Drawing": fname,
                        "Ref": rm["ref"],
                        "Floor": rm["floor_name"],
                        "Name": rm["name"],
                    })
            if room_rows:
                st.dataframe(room_rows, use_container_width=True, hide_index=True)
            else:
                st.info("No rooms detected.")

        with tab5:
            elem_rows = []
            for r in valid:
                fname = r["drawing_data"].filename
                for t in ["doors", "windows", "joinery", "wall_finishes"]:
                    for el in r.get(t, []):
                        elem_rows.append({
                            "Drawing": fname,
                            "Type": t.rstrip("s").title(),
                            "Ref": el.get("ref", el.get("code", "")),
                            "Context": el.get("context", "")[:60],
                        })
            if elem_rows:
                st.dataframe(elem_rows, use_container_width=True, hide_index=True)
            else:
                st.info("No elements detected.")

        # Export buttons
        st.divider()
        col1, col2, col3 = st.columns([1, 1, 4])
        
        if export_excel and col1.button("💾 Download Excel", type="primary"):
            tmp_xlsx = Path(tempfile.mkdtemp()) / "BuildScan_Results.xlsx"
            ExcelExporter().export_drawings(valid, tmp_xlsx)
            with open(tmp_xlsx, "rb") as f:
                st.download_button("📥 BuildScan_Results.xlsx", f.read(),
                                 file_name="BuildScan_Results.xlsx",
                                 mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

        if export_json and col2.button("💾 Download JSON"):
            tmp_json = Path(tempfile.mkdtemp()) / "BuildScan_Results.json"
            JSONExporter().export_drawings(valid, tmp_json)
            with open(tmp_json, "r") as f:
                st.download_button("📥 BuildScan_Results.json", f.read(),
                                 file_name="BuildScan_Results.json",
                                 mime="application/json")

        # ═══════ SEARCH ═══════
        st.divider()
        st.subheader("🔍 Search Across Drawings")
        search_query = st.text_input("Search text (room ref, size, level, any keyword)",
                                     placeholder="e.g. FCU, R1.07, 1200x94, WF29")
        if search_query and valid:
            from buildscan.tools.search import DrawingSearch
            searcher = DrawingSearch(valid)
            matches = searcher.search_text(search_query)
            if matches:
                st.success(f"Found {len(matches)} matches for '{search_query}'")
                st.dataframe([{
                    "Drawing": m["filename"],
                    "Text": m["text"],
                    "Page": m["page"],
                } for m in matches[:50]], use_container_width=True, hide_index=True)
            else:
                st.warning(f"No matches for '{search_query}'")

        # ═══════ MATERIAL LIST ═══════
        if valid:
            st.divider()
            st.subheader("📋 Material Summary")
            from buildscan.tools.material_list import MaterialListGenerator
            materials = MaterialListGenerator().generate(valid)
            
            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Doors", materials["doors"]["count"])
            mc2.metric("Windows", materials["windows"]["count"])
            mc3.metric("Joinery", materials["joinery"]["count"])
            mc4.metric("Wall Finishes", materials["wall_finishes"]["count"])

            with st.expander("Door Schedule"):
                if materials["doors"]["items"]:
                    st.dataframe(materials["doors"]["items"], use_container_width=True, hide_index=True)
            with st.expander("Window Schedule"):
                if materials["windows"]["items"]:
                    st.dataframe(materials["windows"]["items"], use_container_width=True, hide_index=True)
            with st.expander("Joinery Schedule"):
                if materials["joinery"]["items"]:
                    st.dataframe(materials["joinery"]["items"], use_container_width=True, hide_index=True)

        # ═══════ REVISION COMPARE ═══════
        st.divider()
        st.subheader("🔄 Compare Revisions")
        rc1, rc2 = st.columns(2)
        rev_a = rc1.file_uploader("Rev A (older)", type=["pdf"], key="rev_a")
        rev_b = rc2.file_uploader("Rev B (newer)", type=["pdf"], key="rev_b")
        
        if rev_a and rev_b and st.button("🔍 Compare", type="primary"):
            from buildscan.tools.revision_compare import RevisionComparer
            tmp_a = Path(tempfile.mkdtemp()) / rev_a.name
            tmp_b = Path(tempfile.mkdtemp()) / rev_b.name
            tmp_a.write_bytes(rev_a.read())
            tmp_b.write_bytes(rev_b.read())
            
            with st.spinner("Comparing..."):
                comp = RevisionComparer()
                diff = comp.compare(tmp_a, tmp_b)
            
            st.markdown(f"**{diff['file_a']}** (Rev {diff['rev_a']}) → **{diff['file_b']}** (Rev {diff['rev_b']})")
            
            dc1, dc2, dc3 = st.columns(3)
            dc1.metric("Text Added", diff["summary"]["text_added"])
            dc2.metric("Text Removed", diff["summary"]["text_removed"])
            dc3.metric("Change %", f"{diff['summary']['change_ratio']}%")
            
            if diff["sizes_added"]:
                st.markdown(f"**New sizes:** {', '.join(diff['sizes_added'])}")
            if diff["sizes_removed"]:
                st.markdown(f"**Removed sizes:** {', '.join(diff['sizes_removed'])}")
            if diff["text_added"]:
                with st.expander(f"Added text ({len(diff['text_added'])})"):
                    for t in diff["text_added"][:30]:
                        st.markdown(f"+ `{t}`")
            if diff["text_removed"]:
                with st.expander(f"Removed text ({len(diff['text_removed'])})"):
                    for t in diff["text_removed"][:30]:
                        st.markdown(f"- `{t}`")


if __name__ == "__main__":
    main()
