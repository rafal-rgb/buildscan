"""Generate a full set of fictional construction drawings for BuildScan demo.

Fictional project: 48 Oakwood Gardens, London NW3 2PQ
Client: Mr & Mrs J. Thompson
Architect: Studio Nova LLP
MEP: Greenfield Engineering
Structural: Hartwell Associates

3-storey Victorian house refurbishment + rear extension.
Similar scale to a real London high-end residential project.
"""
import pymupdf
from pathlib import Path

OUTPUT = Path(__file__).parent.parent / "samples" / "48_Oakwood_Gardens"
OUTPUT.mkdir(parents=True, exist_ok=True)

A3L = (1190.55, 841.89)
A2L = (1683.78, 1190.55)

PROJECT = "48 OAKWOOD GARDENS, LONDON NW3 2PQ"
CLIENT = "Mr & Mrs J. Thompson"
ARCHITECT = "STUDIO NOVA LLP"
ARCH_ADDR = "15 Camden Square, London NW1 9XA"
MEP = "GREENFIELD ENGINEERING"
STRUCT = "HARTWELL ASSOCIATES"


def title_block(page, dwg_no, rev, title, scale, paper, status="FOR TENDER", w=1157, h=809):
    """Draw a standard title block."""
    tb_x = w - 400
    tb_y = h - 90
    page.draw_rect(pymupdf.Rect(tb_x, tb_y, w-3, h-3), color=(0,0,0), width=1)
    page.draw_line(pymupdf.Point(tb_x, tb_y+30), pymupdf.Point(w-3, tb_y+30), color=(0,0,0), width=0.5)
    page.draw_line(pymupdf.Point(tb_x, tb_y+60), pymupdf.Point(w-3, tb_y+60), color=(0,0,0), width=0.5)
    page.draw_line(pymupdf.Point(tb_x+250, tb_y), pymupdf.Point(tb_x+250, tb_y+90), color=(0,0,0), width=0.5)
    
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+12), ARCHITECT, fontsize=7, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+22), ARCH_ADDR, fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+42), "project", fontsize=5, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+52), PROJECT, fontsize=7, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+72), "drawing title", fontsize=5, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+5, tb_y+82), title, fontsize=7, fontname="hebo")
    
    page.insert_text(pymupdf.Point(tb_x+255, tb_y+12), f"scale  {scale}", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+255, tb_y+42), f"drawing no", fontsize=5, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+255, tb_y+55), dwg_no, fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+340, tb_y+42), "rev", fontsize=5, fontname="helv", color=(0.5,0.5,0.5))
    page.insert_text(pymupdf.Point(tb_x+345, tb_y+55), rev, fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+255, tb_y+72), f"client  {CLIENT}", fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+255, tb_y+82), status, fontsize=7, fontname="hebo")


def border(page, w=1157, h=809):
    page.draw_rect(pymupdf.Rect(30, 30, w+3, h+3), color=(0,0,0), width=1.5)
    page.draw_rect(pymupdf.Rect(33, 33, w, h), color=(0,0,0), width=0.5)


def make_ground_floor_plan():
    doc = pymupdf.open()
    page = doc.new_page(width=A3L[0], height=A3L[1])
    border(page)
    title_block(page, "2601_100", "B", "Ground Floor Plan", "1:50 @ A3", "A3", "FOR CONSTRUCTION")
    
    # Rooms
    rooms = [
        (80, 80, 320, 280, "R0.01", "Entrance Hall"),
        (320, 80, 600, 280, "R0.02", "Living Room"),
        (600, 80, 800, 280, "R0.03", "Dining Room"),
        (80, 280, 320, 480, "R0.04", "Study"),
        (320, 280, 600, 530, "R0.05", "Kitchen"),
        (600, 280, 800, 480, "R0.06", "Pantry"),
        (80, 480, 250, 600, "R0.07", "WC"),
        (250, 480, 450, 600, "R0.08", "Utility"),
        (600, 480, 800, 600, "R0.09", "Family Room"),
    ]
    
    for x1, y1, x2, y2, ref, name in rooms:
        page.draw_rect(pymupdf.Rect(x1, y1, x2, y2), color=(0,0,0), width=1.5)
        page.insert_text(pymupdf.Point(x1+8, y1+18), ref, fontsize=7, fontname="hebo")
        page.insert_text(pymupdf.Point(x1+8, y1+30), name, fontsize=6, fontname="helv")
    
    # Doors
    for label, x, y in [("D0.01",310,150), ("D0.02",310,350), ("D0.03",590,150),
                         ("D0.04",590,350), ("D0.05",240,500), ("D0.06",590,500)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    # Windows
    for label, x, y in [("W0.01",400,78), ("W0.02",680,78), ("W0.03",150,78),
                         ("W0.04",400,532), ("W0.05",700,280)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    # Wall finishes
    for code, x, y in [("WF01",100,100), ("WF02",340,100), ("WF03",620,100),
                        ("WF01",100,300), ("WF04",340,300), ("WF03",620,300)]:
        page.insert_text(pymupdf.Point(x, y+50), code, fontsize=5, fontname="helv", color=(0.4,0.4,0.4))
    
    # Joinery
    for label, x, y in [("J0.01",90,250), ("J0.02",340,250), ("J0.03",620,460)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    # Levels
    page.insert_text(pymupdf.Point(850, 580), "FFL +77,500", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(850, 100), "FCL +80,250", fontsize=7, fontname="helv")
    
    doc.save(str(OUTPUT / "2601_100B_GF_Plan.pdf"))
    doc.close()


def make_first_floor_plan():
    doc = pymupdf.open()
    page = doc.new_page(width=A3L[0], height=A3L[1])
    border(page)
    title_block(page, "2601_101", "A", "First Floor Plan", "1:50 @ A3", "A3")
    
    rooms = [
        (80, 80, 350, 300, "R1.01", "Master Bedroom"),
        (350, 80, 550, 300, "R1.02", "Master En Suite"),
        (550, 80, 800, 300, "R1.03", "Master Dressing"),
        (80, 300, 300, 500, "R1.04", "Bedroom 2"),
        (300, 300, 500, 500, "R1.05", "Bedroom 3"),
        (500, 300, 650, 500, "R1.06", "Bathroom"),
        (650, 300, 800, 500, "R1.07", "Landing"),
        (80, 500, 350, 600, "R1.08", "Bedroom 2 En Suite"),
    ]
    
    for x1, y1, x2, y2, ref, name in rooms:
        page.draw_rect(pymupdf.Rect(x1, y1, x2, y2), color=(0,0,0), width=1.5)
        page.insert_text(pymupdf.Point(x1+8, y1+18), ref, fontsize=7, fontname="hebo")
        page.insert_text(pymupdf.Point(x1+8, y1+30), name, fontsize=6, fontname="helv")
    
    for label, x, y in [("D1.01",340,180), ("D1.02",540,180), ("D1.03",290,380),
                         ("D1.04",490,380), ("D1.05",640,380), ("D1.06",340,520)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    for label, x, y in [("W1.01",180,78), ("W1.02",650,78), ("W1.03",180,300),
                         ("W1.04",380,300), ("W1.05",700,78)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    for label, x, y in [("J1.01",90,270), ("J1.02",560,270), ("J1.03",310,470),
                         ("J1.04",660,470)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    for code, x, y in [("WF05",100,100), ("WF06",370,100), ("WF05",100,320),
                        ("WF05",320,320), ("WF07",520,320)]:
        page.insert_text(pymupdf.Point(x, y+50), code, fontsize=5, fontname="helv", color=(0.4,0.4,0.4))
    
    page.insert_text(pymupdf.Point(850, 580), "FFL +80,350", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(850, 100), "FCL +83,100", fontsize=7, fontname="helv")
    
    doc.save(str(OUTPUT / "2601_101A_FF_Plan.pdf"))
    doc.close()


def make_second_floor_plan():
    doc = pymupdf.open()
    page = doc.new_page(width=A3L[0], height=A3L[1])
    border(page)
    title_block(page, "2601_102", "A", "Second Floor Plan", "1:50 @ A3", "A3")
    
    rooms = [
        (80, 80, 400, 350, "R2.01", "Guest Suite"),
        (400, 80, 600, 250, "R2.02", "Guest En Suite"),
        (600, 80, 800, 350, "R2.03", "Study / Office"),
        (80, 350, 400, 550, "R2.04", "Playroom"),
        (400, 350, 600, 550, "R2.05", "Laundry"),
        (600, 350, 800, 550, "R2.06", "Storage"),
    ]
    
    for x1, y1, x2, y2, ref, name in rooms:
        page.draw_rect(pymupdf.Rect(x1, y1, x2, y2), color=(0,0,0), width=1.5)
        page.insert_text(pymupdf.Point(x1+8, y1+18), ref, fontsize=7, fontname="hebo")
        page.insert_text(pymupdf.Point(x1+8, y1+30), name, fontsize=6, fontname="helv")
    
    for label, x, y in [("D2.01",390,200), ("D2.02",590,200), ("D2.03",390,420),
                         ("D2.04",590,420)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    for label, x, y in [("W2.01",200,78), ("W2.02",680,78), ("W2.03",200,350)]:
        page.insert_text(pymupdf.Point(x, y), label, fontsize=5, fontname="helv")
    
    page.insert_text(pymupdf.Point(850, 530), "FFL +83,200", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(850, 100), "FCL +85,750", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(850, 70), "+86,600 Ridge", fontsize=7, fontname="helv")
    
    doc.save(str(OUTPUT / "2601_102A_SF_Plan.pdf"))
    doc.close()


def make_section():
    doc = pymupdf.open()
    page = doc.new_page(width=A2L[0], height=A2L[1])
    page.draw_rect(pymupdf.Rect(30, 30, 1650, 1160), color=(0,0,0), width=1.5)
    title_block(page, "2601_300", "A", "Proposed Section AA", "1:50 @ A2", "A2", w=1650, h=1160)
    
    # Levels
    levels = [
        ("+77,500 Ground FFL", 900),
        ("+80,250 Ground FCL", 700),
        ("+80,350 First FFL", 680),
        ("+83,100 First FCL", 480),
        ("+83,200 Second FFL", 460),
        ("+85,750 Second FCL", 280),
        ("+86,600 Main Ridge", 220),
        ("+86,200 Outrigger Ridge", 250),
    ]
    for text, y in levels:
        page.draw_line(pymupdf.Point(100, y), pymupdf.Point(1400, y), color=(0,0,0), width=0.5)
        page.insert_text(pymupdf.Point(1410, y+5), text, fontsize=7, fontname="helv")
    
    # Wall types
    page.insert_text(pymupdf.Point(100, 950), "Legend:", fontsize=8, fontname="hebo")
    page.insert_text(pymupdf.Point(100, 965), "01 - timber cladding on timber frame", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 978), "02 - brick cavity wall with insulation", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 991), "40 - plasterboard ceiling, insulation above", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 1004), "41 - plasterboard bulkhead/downstand", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 1017), "42 - suspended dropped ceiling", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 1030), "60 - concealed RWP in wall", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(100, 1043), "64 - AC units within acoustic enclosure", fontsize=6, fontname="helv")
    
    doc.save(str(OUTPUT / "2601_300A_Section_AA.pdf"))
    doc.close()


def make_mep_plan():
    doc = pymupdf.open()
    page = doc.new_page(width=A3L[0], height=A3L[1])
    border(page)
    
    # MEP title block
    tb_x = 757
    tb_y = 720
    page.draw_rect(pymupdf.Rect(tb_x, tb_y, 1157, 809), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+15), MEP, fontsize=8, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+28), "Duke House, Duke Street, Woking GU21 5BA", fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+55), PROJECT, fontsize=7, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+10, tb_y+82), "First Floor Ventilation Services Layout", fontsize=7, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+28), "1:50 @ A3", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+55), "2601/M/202", fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+345, tb_y+55), "C0", fontsize=10, fontname="hebo")
    page.insert_text(pymupdf.Point(tb_x+250, tb_y+82), "FOR CONSTRUCTION", fontsize=7, fontname="hebo")
    
    # FCU schedule
    page.insert_text(pymupdf.Point(80, 60), "Schedule AC Units First Floor", fontsize=8, fontname="hebo")
    schedule = [
        "FCU.FF01  Master Bedroom   FXDA25A  Daikin VRV  250x900x620  Ceiling Mounted",
        "FCU.FF02  Bedroom 2        FXSA25A  Daikin VRV  300x700x800  Ceiling Mounted",
        "FCU.FF03  Bedroom 3        FXSA32A  Daikin VRV  300x700x800  Ceiling Mounted",
    ]
    for i, line in enumerate(schedule):
        page.insert_text(pymupdf.Point(80, 80+i*14), line, fontsize=6, fontname="helv")
    
    # Grille schedule
    page.insert_text(pymupdf.Point(80, 140), "Schedule of Supply Grilles", fontsize=8, fontname="hebo")
    grilles = [
        "FCU.FF01  Brooke Air 2F/RPF  1200x94   Master Bedroom  Wall Mounted  RAL 9001",
        "FCU.FF02  Brooke Air 3F/RPF   900x139  Bedroom 2       Wall Mounted  RAL 9010",
        "FCU.FF03  Brooke Air 2F/RPF  1000x94   Bedroom 3       Wall Mounted  RAL 7001",
    ]
    for i, line in enumerate(grilles):
        page.insert_text(pymupdf.Point(80, 160+i*14), line, fontsize=6, fontname="helv")
    
    # AC labels on plan
    page.insert_text(pymupdf.Point(200, 350), "FCU.FF01 Daikin FXDA25", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(200, 365), "SUPPLY AND RETURN AT HL IN CEILING PLENUM", fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(200, 450), "FCU.FF02 Daikin FXSA25", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(200, 465), "SUPPLY AT HL IN CEILING PLENUM", fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(500, 350), "FCU.FF03 Daikin FXSA32", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(500, 365), "FCU SUPPLY AT HL IN CEILING PLENUM", fontsize=5, fontname="helv")
    page.insert_text(pymupdf.Point(500, 380), "RETURN AT HL IN CEILING PLENUM", fontsize=5, fontname="helv")
    
    # Condenser note
    page.insert_text(pymupdf.Point(80, 600), "2x Condenser Daikin RXYSA4AV1  1100w x 460d x 869h  Single phase", fontsize=6, fontname="helv")
    
    doc.save(str(OUTPUT / "2601_M_202_C0_FF_MEP.pdf"))
    doc.close()


def make_elevation():
    doc = pymupdf.open()
    page = doc.new_page(width=A3L[0], height=A3L[1])
    border(page)
    title_block(page, "2601_948", "A", "R1.01 Master Bedroom Elevations", "1:20 @ A3", "A3")
    
    floor_y = 650
    ceil_y = 200
    
    # Elevation A
    page.insert_text(pymupdf.Point(80, 170), "R1.01 Master Bedroom  Elevation A", fontsize=9, fontname="hebo")
    page.draw_line(pymupdf.Point(80, floor_y), pymupdf.Point(550, floor_y), color=(0,0,0), width=1.5)
    page.draw_line(pymupdf.Point(80, ceil_y), pymupdf.Point(550, ceil_y), color=(0,0,0), width=1)
    page.draw_line(pymupdf.Point(80, ceil_y), pymupdf.Point(80, floor_y), color=(0,0,0), width=1.5)
    page.draw_line(pymupdf.Point(550, ceil_y), pymupdf.Point(550, floor_y), color=(0,0,0), width=1.5)
    
    page.insert_text(pymupdf.Point(560, floor_y+5), "FFL +80,350", fontsize=7, fontname="helv")
    page.insert_text(pymupdf.Point(560, ceil_y+5), "FCL +83,100", fontsize=7, fontname="helv")
    
    # Window
    page.draw_rect(pymupdf.Rect(200, 350, 420, 580), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(205, 345), "W1.01", fontsize=6, fontname="helv")
    
    # AC grille
    page.draw_rect(pymupdf.Rect(150, ceil_y+15, 350, ceil_y+28), color=(0,0,0), width=0.8)
    page.insert_text(pymupdf.Point(360, ceil_y+25), "plastered ventilation grilles for AC", fontsize=5, fontname="helv", color=(0.3,0.3,0.3))
    
    # Wall finish
    page.insert_text(pymupdf.Point(100, ceil_y+45), "WF05", fontsize=6, fontname="helv")
    page.insert_text(pymupdf.Point(430, ceil_y+45), "WF06", fontsize=6, fontname="helv")
    
    # Joinery
    page.draw_rect(pymupdf.Rect(90, 380, 180, floor_y), color=(0,0,0), width=0.8)
    page.insert_text(pymupdf.Point(95, 375), "J1.01", fontsize=6, fontname="helv")
    
    # Door
    page.draw_rect(pymupdf.Rect(460, 280, 540, floor_y), color=(0,0,0), width=1)
    page.insert_text(pymupdf.Point(465, 275), "D1.01  826x2040", fontsize=5, fontname="helv")
    
    # Dimension
    page.insert_text(pymupdf.Point(560, (ceil_y+floor_y)//2), "2750", fontsize=7, fontname="helv")
    
    # Bulkhead note
    page.insert_text(pymupdf.Point(150, ceil_y-10), "bulkhead for AC", fontsize=5, fontname="helv", color=(0.4,0.4,0.4))
    
    doc.save(str(OUTPUT / "2601_948A_R101_Elevation.pdf"))
    doc.close()


if __name__ == "__main__":
    make_ground_floor_plan()
    make_first_floor_plan()
    make_second_floor_plan()
    make_section()
    make_mep_plan()
    make_elevation()
    
    print(f"Generated {len(list(OUTPUT.glob('*.pdf')))} sample drawings in {OUTPUT}")
    for f in sorted(OUTPUT.glob("*.pdf")):
        print(f"  {f.name}")
