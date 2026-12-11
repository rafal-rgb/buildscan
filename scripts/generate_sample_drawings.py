"""Generate sample construction drawings for BuildScan demos.

These are FICTIONAL drawings - no real project data.
Safe for public use in README, demos, tutorials.
"""
import pymupdf
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent.parent / "samples"
OUTPUT_DIR.mkdir(exist_ok=True)

# Paper sizes in points (1pt = 1/72 inch)
A3_LANDSCAPE = (1190.55, 841.89)
A2_LANDSCAPE = (1683.78, 1190.55)


def create_sample_elevation():
    """Create a sample internal elevation drawing."""
    doc = pymupdf.open()
    page = doc.new_page(width=A3_LANDSCAPE[0], height=A3_LANDSCAPE[1])
    
    # Drawing border
    page.draw_rect(pymupdf.Rect(30, 30, 1160, 812), color=(0,0,0), width=1.5)
    page.draw_rect(pymupdf.Rect(33, 33, 1157, 809), color=(0,0,0), width=0.5)
    
    # Title block (bottom right)
    tb_x = 750
    tb_y = 720
    page.draw_rect(pymupdf.Rect(tb_x, tb_y, 1157, 809), color=(0,0,0), width=1)
    
    # Title block content
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+15), "SAMPLE ARCHITECTS LLP", fontsize=8, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+28), "123 Design Street, London EC1A 1BB", fontsize=6, fontname="helv")
    
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+45), "project", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+58), "42 SAMPLE ROAD, LONDON NW1 1AA", fontsize=8, fontname="hebo")
    
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+75), "drawing title", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+88), "R1.01 Master Bedroom Elevations", fontsize=8, fontname="hebo")
    
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+15), "scale", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+28), "1:20 @ A3", fontsize=8, fontname="helv")
    
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+45), "drawing no", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+58), "2501_939", fontsize=10, fontname="hebo")
    
    page.insert_text(pymupdf.Point(tb_x+340, tb_y+58), "rev", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+340, tb_y+72), "A", fontsize=10, fontname="hebo")
    
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+75), "client", fontsize=6, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+88), "Mr & Mrs Sample", fontsize=7, fontname="helv")
    
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+28+73), "FOR TENDER", fontsize=9, fontname="hebo")
    
    # Elevation drawing area
    # Floor line
    floor_y = 650
    ceil_y = 200
    left_x = 100
    right_x = 700
    
    # Floor
    page.draw_line(pymupdf.Point(left_x, floor_y), pymupdf.Point(right_x, floor_y), color=(0,0,0), width=1.5)
    page.insert_text(pymupdf.Point(right_x+10, floor_y+5), "FFL +80,430", fontsize=7, fontname="helv")
    
    # Ceiling
    page.draw_line(pymupdf.Point(left_x, ceil_y), pymupdf.Point(right_x, ceil_y), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(right_x+10, ceil_y+5), "FCL +82,980", fontsize=7, fontname="helv")
    
    # Walls
    page.draw_line(pymupdf.Point(left_x, ceil_y), pymupdf.Point(left_x, floor_y), color=(0,0,0), width=1.5)
    page.draw_line(pymupdf.Point(right_x, ceil_y), pymupdf.Point(right_x, floor_y), color=(0,0,0), width=1.5)
    
    # Window
    win_x1, win_x2 = 250, 450
    win_y1, win_y2 = 350, 580
    page.draw_rect(pymupdf.Rect(win_x1, win_y1, win_x2, win_y2), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(win_x1+5, win_y1-5), "W1.01", fontsize=7, fontname="helv")
    
    # Door
    door_x1, door_x2 = 550, 630
    door_y = floor_y
    page.draw_rect(pymupdf.Rect(door_x1, 280, door_x2, door_y), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(door_x1+5, 275), "D1.01", fontsize=7, fontname="helv")
    
    # Joinery
    page.draw_rect(pymupdf.Rect(120, 300, 220, floor_y), color=(0,0,0), width=0.8)
    page.insert_text(pymupdf.Point(125, 295), "J1.01", fontsize=7, fontname="helv")
    
    # Wall finish labels
    page.insert_text(pymupdf.Point(130, ceil_y+30), "WF29", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(470, ceil_y+30), "WF25", fontsize=7, fontname="helv")
    
    # AC grille at high level
    grille_y = ceil_y + 20
    page.draw_rect(pymupdf.Rect(300, grille_y, 450, grille_y+15), color=(0,0,0), width=0.8)
    page.insert_text(pymupdf.Point(310, grille_y+12), "AC supply grille 1200x94", fontsize=5, fontname="helv")
    
    # Room label
    page.insert_text(pymupdf.Point(100, 170), "R1.01 Master Bedroom  Elevation A", fontsize=10, fontname="hebo")
    
    # Dimension: room width
    page.insert_text(pymupdf.Point(350, floor_y+20), "3400", fontsize=7, fontname="helv")
    
    # Dimension: ceiling height
    page.insert_text(pymupdf.Point(right_x+10, (ceil_y+floor_y)/2), "2550", fontsize=7, fontname="helv")
    
    # Size reference
    page.insert_text(pymupdf.Point(555, 270), "800x2100", fontsize=6, fontname="helv")
    
    # Bulkhead for AC
    page.insert_text(pymupdf.Point(300, ceil_y-10), "bulkhead for AC", fontsize=6, fontname="helv", color=(0.3,0.3,0.3))
    
    path = OUTPUT_DIR / "sample_elevation_2501_939A.pdf"
    doc.save(str(path))
    doc.close()
    return path


def create_sample_floor_plan():
    """Create a sample floor plan drawing."""
    doc = pymupdf.open()
    page = doc.new_page(width=A3_LANDSCAPE[0], height=A3_LANDSCAPE[1])
    
    # Border
    page.draw_rect(pymupdf.Rect(30, 30, 1160, 812), color=(0,0,0), width=1.5)
    
    # Title block
    tb_x = 750
    tb_y = 720
    page.draw_rect(pymupdf.Rect(tb_x, tb_y, 1157, 809), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+15), "SAMPLE ARCHITECTS LLP", fontsize=8, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+58), "42 SAMPLE ROAD, LONDON NW1 1AA", fontsize=8, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+88), "First Floor Plan", fontsize=8, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+28), "1:50 @ A3", fontsize=8, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+58), "2501_101", fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+340, tb_y+58), "B", fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+28+73), "FOR CONSTRUCTION", fontsize=9, fontname="hebo")
    
    # Floor plan - simplified rooms
    rooms = [
        (100, 100, 350, 350, "R1.01", "Master Bedroom"),
        (350, 100, 550, 300, "R1.02", "En Suite"),
        (100, 350, 300, 550, "R1.03", "Bedroom 2"),
        (300, 300, 550, 550, "R1.04", "Landing"),
        (550, 100, 700, 350, "R1.05", "Bedroom 3"),
        (550, 350, 700, 550, "R1.06", "Bathroom"),
    ]
    
    for x1, y1, x2, y2, ref, name in rooms:
        page.draw_rect(pymupdf.Rect(x1, y1, x2, y2), color=(0,0,0), width=1.5)
        page.insert_text(pymupdf.Point(x1+10, y1+20), ref, fontsize=8, fontname="hebo")
        page.insert_text(pymupdf.Point(x1+10, y1+35), name, fontsize=7, fontname="helv")
    
    # Doors
    for dx, dy in [(340, 200), (300, 400), (540, 200), (540, 400)]:
        page.draw_rect(pymupdf.Rect(dx-5, dy, dx+5, dy+40), color=(0,0,0), width=0.8)
    
    # Windows
    for wx1, wy in [(150, 100), (400, 100), (600, 100)]:
        page.draw_line(pymupdf.Point(wx1, wy), pymupdf.Point(wx1+80, wy), color=(0,0,0), width=2)
    
    # Door/window refs
    page.insert_text(pymupdf.Point(335, 195), "D1.01", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(295, 395), "D1.02", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(150, 92), "W1.01", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(400, 92), "W1.02", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(600, 92), "W1.03", fontsize=6, fontname="helv")
    
    # Joinery
    page.insert_text(pymupdf.Point(110, 300), "J1.01", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(560, 300), "J1.02", fontsize=6, fontname="helv")
    
    path = OUTPUT_DIR / "sample_floorplan_2501_101B.pdf"
    doc.save(str(path))
    doc.close()
    return path


if __name__ == "__main__":
    p1 = create_sample_elevation()
    print(f"Created: {p1}")
    p2 = create_sample_floor_plan()
    print(f"Created: {p2}")
    print("\nSample drawings ready for demos!")
