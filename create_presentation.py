"""Generate the 7-slide Smart Parking Manager PPT and a short demo video."""

from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'presentation_assets'
TILES = ASSETS / 'tiles'
OUT_PPTX = ROOT / 'Smart_Parking_Manager_Presentation.pptx'
OUT_VIDEO = ASSETS / 'Smart_Parking_Demo.mp4'

PROJECT_NAME = 'Smart Parking Manager'
TEAM_MEMBERS = 'Nitin  ·  [Add team member names]'
COURSE = 'E1CAB603 – Mastering Python: From Basics to Advanced'
UNIVERSITY = 'Alliance University – Alliance School of Advance Computing'
PROGRAM = 'MCA, Semester I  ·  Batch 2026–2028'

GREEN = RGBColor(0x0F, 0x6B, 0x4C)
GREEN_DARK = RGBColor(0x0A, 0x3D, 0x2C)
MINT = RGBColor(0xE7, 0xF4, 0xEE)
AMBER = RGBColor(0xD9, 0x77, 0x06)
INK = RGBColor(0x1C, 0x24, 0x20)
MUTED = RGBColor(0x5C, 0x6B, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xF6, 0xF4, 0xEF)
LINE = RGBColor(0xD7, 0xDD, 0xD8)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SLIDE_W = prs.slide_width
SLIDE_H = prs.slide_height


def rect(slide, left, top, width, height, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    box = slide.shapes.add_shape(shape, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    if line is None:
        box.line.fill.background()
    else:
        box.line.color.rgb = line
        box.line.width = Pt(1)
    box.shadow.inherit = False
    return box


def text(slide, left, top, width, height, value, size=16, bold=False, color=INK,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.05)
    for index, line in enumerate(value.split('\n')):
        para = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        para.alignment = align
        run = para.add_run()
        run.text = line
        run.font.name = 'Calibri'
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def bullets(slide, left, top, width, height, items, size=15, color=INK, marker='•', spacing=6):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for index, item in enumerate(items):
        para = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        para.space_after = Pt(spacing)
        run = para.add_run()
        run.text = f'{marker}  {item}'
        run.font.name = 'Calibri'
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def card(slide, left, top, width, height, title, items, accent=GREEN, size=14, spacing=6):
    rect(slide, left, top, width, height, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE).adjustments[0] = 0.06
    rect(slide, left, top + Inches(0.18), Inches(0.08), Inches(0.5), accent)
    text(slide, left + Inches(0.25), top + Inches(0.15), width - Inches(0.4), Inches(0.55),
         title, size=18, bold=True, color=GREEN_DARK)
    bullets(slide, left + Inches(0.25), top + Inches(0.75), width - Inches(0.45),
            height - Inches(0.85), items, size=size, spacing=spacing)


def content_slide(number, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, CREAM)
    rect(slide, 0, 0, SLIDE_W, Inches(1.15), GREEN_DARK)
    rect(slide, 0, Inches(1.15), SLIDE_W, Inches(0.06), AMBER)
    text(slide, Inches(0.55), Inches(0.18), Inches(1.0), Inches(0.8), f'{number:02d}',
         size=34, bold=True, color=AMBER)
    text(slide, Inches(1.45), Inches(0.2), Inches(11), Inches(0.55), title,
         size=28, bold=True, color=WHITE)
    text(slide, Inches(1.47), Inches(0.68), Inches(11), Inches(0.4), subtitle,
         size=14, color=RGBColor(0xB9, 0xD9, 0xCB))
    text(slide, Inches(0.55), Inches(7.08), Inches(9), Inches(0.3),
         f'{PROJECT_NAME}  ·  {COURSE}', size=10, color=MUTED)
    text(slide, Inches(11.8), Inches(7.08), Inches(1.0), Inches(0.3), f'{number} / 7',
         size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    return slide


def make_tile(name, ratio=16 / 10):
    """Crop a screenshot from the top to a uniform aspect ratio for grids."""
    TILES.mkdir(exist_ok=True)
    source = Image.open(ASSETS / name).convert('RGB')
    width, height = source.size
    # Wide viewport captures keep the page content in the centre column only
    if width > 2000:
        source = source.crop((int(width * 0.22), 0, int(width * 0.78), height))
        width, height = source.size
    target_h = int(width / ratio)
    if target_h <= height:
        cropped = source.crop((0, 0, width, target_h))
    else:
        target_w = int(height * ratio)
        offset = (width - target_w) // 2
        cropped = source.crop((offset, 0, offset + target_w, height))
    out = TILES / name
    cropped.save(out)
    return out


def picture(slide, path, left, top, width, height):
    rect(slide, left - Inches(0.04), top - Inches(0.04), width + Inches(0.08),
         height + Inches(0.08), WHITE, line=LINE)
    slide.shapes.add_picture(str(path), left, top, width, height)


# ---------- Slide 1: Project Introduction ----------
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, SLIDE_W, SLIDE_H, GREEN_DARK)
rect(slide, Inches(7.9), 0, Inches(5.433), SLIDE_H, GREEN)
rect(slide, 0, Inches(6.9), SLIDE_W, Inches(0.08), AMBER)
text(slide, Inches(0.7), Inches(0.7), Inches(7), Inches(0.4), 'PROJECT INTRODUCTION',
     size=14, bold=True, color=AMBER)
text(slide, Inches(0.7), Inches(1.15), Inches(7), Inches(1.0), PROJECT_NAME,
     size=44, bold=True, color=WHITE)
text(slide, Inches(0.7), Inches(2.15), Inches(7), Inches(0.8),
     'A Django + SQLite web application to manage shopping-mall parking',
     size=18, color=RGBColor(0xB9, 0xD9, 0xCB))

intro_rows = [
    ('Project Name', PROJECT_NAME),
    ('Team Members', TEAM_MEMBERS),
    ('Course Name', COURSE),
    ('University Name', UNIVERSITY),
]
row_top = Inches(3.25)
for label, value in intro_rows:
    rect(slide, Inches(0.7), row_top, Inches(0.08), Inches(0.62), AMBER)
    text(slide, Inches(0.95), row_top - Inches(0.02), Inches(6.8), Inches(0.3), label.upper(),
         size=11, bold=True, color=AMBER)
    text(slide, Inches(0.95), row_top + Inches(0.24), Inches(6.8), Inches(0.4), value,
         size=16, color=WHITE)
    row_top += Inches(0.85)
text(slide, Inches(0.7), Inches(7.02), Inches(7), Inches(0.35), PROGRAM, size=12,
     color=RGBColor(0xB9, 0xD9, 0xCB))
picture(slide, make_tile('03_parking_map.png'), Inches(8.3), Inches(1.6), Inches(4.65), Inches(2.906))
text(slide, Inches(8.3), Inches(4.65), Inches(4.65), Inches(0.9),
     'Interactive multi-floor parking map\nGreen = available  ·  Amber = occupied',
     size=14, color=WHITE, align=PP_ALIGN.CENTER)

# ---------- Slide 2: Problem Statement & Objectives ----------
slide = content_slide(2, 'Problem Statement & Objectives', 'Why the mall needs a smart parking system')
column_w = Inches(3.95)
gap = Inches(0.25)
left = Inches(0.55)
card(slide, left, Inches(1.6), column_w, Inches(5.2), 'Parking Management Problems', [
    'Manual registers are slow and error-prone',
    'Hard to know which slots are free',
    'Same vehicle can be entered twice',
    'Charges calculated by hand, inconsistently',
    'No live view for the mall manager',
], accent=AMBER, size=17, spacing=14)
card(slide, left + column_w + gap, Inches(1.6), column_w, Inches(5.2), 'Project Objectives', [
    'Secure login for Attendant and Manager',
    'Show every slot with type and status',
    'Allot the first free slot automatically',
    'Record entry and exit times',
    'Calculate charges by fixed rules',
], size=17, spacing=14)
card(slide, left + (column_w + gap) * 2, Inches(1.6), column_w, Inches(5.2), 'Purpose of the Application', [
    'Digitise day-to-day parking operations',
    'Give attendants a fast entry/exit tool',
    'Give managers a read-only live overview',
    'Reduce errors and waiting time at the gate',
], size=17, spacing=14)

# ---------- Slide 3: Proposed Solution & Key Features ----------
slide = content_slide(3, 'Proposed Solution & Key Features', 'One web app covering the full parking cycle')
features = [
    ('Login & Session', ['Username + password', 'Error on wrong details', 'Blocked after 3 failed tries', 'Logout ends the session']),
    ('Parking Slots', ['Table + 2D floor map', 'Slot number, Car/Bike type', 'Free / Occupied status', 'Vehicle number when occupied']),
    ('Vehicle Entry', ['Enter number and type', 'First free slot allotted', 'Entry time recorded', 'Duplicates and full lots refused']),
    ('Exit & Charges', ['Exit time field for testing', 'Rs. 20 first hour', 'Rs. 10 each extra hour', 'Capped at Rs. 100']),
    ('Dashboards', ['Attendant: free / occupied counts', 'Manager: all parked vehicles', 'Manager cannot enter/exit', 'Role-based access control']),
]
feature_w = Inches(2.35)
feature_gap = Inches(0.13)
for index, (title, items) in enumerate(features):
    x = Inches(0.55) + (feature_w + feature_gap) * index
    rect(slide, x, Inches(1.6), feature_w, Inches(5.2), WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE).adjustments[0] = 0.05
    badge = rect(slide, x + Inches(0.25), Inches(1.85), Inches(0.7), Inches(0.7), GREEN, MSO_SHAPE.OVAL)
    text(slide, x + Inches(0.25), Inches(1.85), Inches(0.7), Inches(0.7), str(index + 1),
         size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + Inches(0.2), Inches(2.75), feature_w - Inches(0.35), Inches(0.75), title,
         size=18, bold=True, color=GREEN_DARK)
    bullets(slide, x + Inches(0.2), Inches(3.5), feature_w - Inches(0.35), Inches(3.2), items, size=15, spacing=12)

# ---------- Slide 4: System Workflow ----------
slide = content_slide(4, 'System Workflow', 'From login to slot release')
steps = [
    ('User Login', 'Attendant or Manager signs in; session starts'),
    ('Vehicle Entry', 'Attendant enters vehicle number and type'),
    ('Automatic Slot Allocation', 'First free slot of that type is allotted'),
    ('Entry Time Recording', 'Entry time saved with the parking session'),
    ('Vehicle Exit', 'Attendant enters the exit time'),
    ('Parking Fee Calculation', 'Rs. 20 + Rs. 10 per extra hour, max Rs. 100'),
    ('Slot Release', 'Slot set back to Free for the next vehicle'),
]
step_w = Inches(1.62)
step_gap = Inches(0.2)
start_x = Inches(0.55)
for index, (title, detail) in enumerate(steps):
    x = start_x + (step_w + step_gap) * index
    is_exit_phase = index >= 4
    fill = AMBER if is_exit_phase else GREEN
    head = rect(slide, x, Inches(1.9), step_w, Inches(1.25), fill, MSO_SHAPE.ROUNDED_RECTANGLE)
    head.adjustments[0] = 0.12
    text(slide, x, Inches(1.98), step_w, Inches(0.4), f'STEP {index + 1}', size=11,
         bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(slide, x + Inches(0.05), Inches(2.3), step_w - Inches(0.1), Inches(0.8), title,
         size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    body = rect(slide, x, Inches(3.3), step_w, Inches(1.6), WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE)
    body.adjustments[0] = 0.08
    text(slide, x + Inches(0.1), Inches(3.4), step_w - Inches(0.2), Inches(1.4), detail,
         size=12, color=INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if index < len(steps) - 1:
        arrow = rect(slide, x + step_w + Inches(0.02), Inches(2.4), Inches(0.16), Inches(0.28),
                     MUTED, MSO_SHAPE.RIGHT_ARROW)
rect(slide, Inches(0.55), Inches(5.35), Inches(12.2), Inches(1.4), MINT, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.1
text(slide, Inches(0.85), Inches(5.45), Inches(5.5), Inches(0.4), 'Entry phase (green)',
     size=15, bold=True, color=GREEN_DARK)
text(slide, Inches(0.85), Inches(5.85), Inches(5.6), Inches(0.8),
     'Validations: a vehicle already parked cannot enter again;\nentry is refused when all slots of that type are full.',
     size=13, color=INK)
text(slide, Inches(6.9), Inches(5.45), Inches(5.5), Inches(0.4), 'Exit phase (amber)',
     size=15, bold=True, color=AMBER)
text(slide, Inches(6.9), Inches(5.85), Inches(5.7), Inches(0.8),
     'Part hours count as full hours. Example: 2 h 10 min = 3 hours\n= Rs. 20 + Rs. 10 + Rs. 10 = Rs. 40.',
     size=13, color=INK)

# ---------- Slide 5: Technology Stack & System Architecture ----------
slide = content_slide(5, 'Technology Stack & System Architecture', 'Django MVT pattern with an SQLite database')
stack = [
    ('Python / Django', 'Backend logic, views, forms, authentication and sessions'),
    ('HTML, CSS, JavaScript', 'Django templates, responsive styling, floor-tab switching'),
    ('SQLite Database', 'Lightweight file database built into Python'),
]
for index, (title, detail) in enumerate(stack):
    y = Inches(1.6) + Inches(1.15) * index
    rect(slide, Inches(0.55), y, Inches(5.3), Inches(1.0), WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE).adjustments[0] = 0.1
    rect(slide, Inches(0.55), y, Inches(0.1), Inches(1.0), GREEN)
    text(slide, Inches(0.8), y + Inches(0.08), Inches(5), Inches(0.4), title, size=17, bold=True, color=GREEN_DARK)
    text(slide, Inches(0.8), y + Inches(0.48), Inches(5), Inches(0.5), detail, size=12, color=MUTED)
card(slide, Inches(0.55), Inches(5.1), Inches(5.3), Inches(1.75), 'Database Management', [
    'Tables: UserProfile, ParkingSlot, ParkingSession',
    'Django ORM + migrations; atomic entry/exit updates',
], size=12)

text(slide, Inches(6.3), Inches(1.5), Inches(6.5), Inches(0.4), 'Frontend and Backend Architecture',
     size=17, bold=True, color=GREEN_DARK)
layers = [
    ('Browser (Frontend)', 'HTML templates · CSS · JavaScript', WHITE, GREEN_DARK),
    ('Django URLs & Views', 'Login, map, entry, exit, dashboards', GREEN, WHITE),
    ('Forms & Billing Logic', 'Validation · fee calculation · role checks', GREEN, WHITE),
    ('Models (Django ORM)', 'UserProfile · ParkingSlot · ParkingSession', GREEN_DARK, WHITE),
    ('SQLite Database', 'db.sqlite3', AMBER, WHITE),
]
layer_y = Inches(2.0)
for index, (title, detail, fill, color) in enumerate(layers):
    layer = rect(slide, Inches(6.3), layer_y, Inches(6.45), Inches(0.82), fill,
                 MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE if fill == WHITE else None)
    layer.adjustments[0] = 0.15
    text(slide, Inches(6.5), layer_y + Inches(0.05), Inches(3.2), Inches(0.72), title,
         size=15, bold=True, color=color, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, Inches(9.5), layer_y + Inches(0.05), Inches(3.15), Inches(0.72), detail,
         size=11, color=color, anchor=MSO_ANCHOR.MIDDLE)
    if index < len(layers) - 1:
        rect(slide, Inches(9.38), layer_y + Inches(0.84), Inches(0.22), Inches(0.12), MUTED, MSO_SHAPE.DOWN_ARROW)
    layer_y += Inches(0.97)

# ---------- Slide 6: Application Screenshots & Implementation ----------
slide = content_slide(6, 'Application Screenshots & Implementation', 'Real screens from the running application')
shots = [
    ('01_login.png', 'Login Page'),
    ('07_dashboard.png', 'Attendant Dashboard'),
    ('08_manager_dashboard.png', 'Manager Dashboard'),
    ('09_slots_table.png', 'Parking Slots Table'),
    ('04_entry_form.png', 'Vehicle Entry Form'),
    ('06_exit_form.png', 'Vehicle Exit and Charges'),
]
tile_w = Inches(3.6)
tile_h = Inches(3.6 / 1.6)
tile_gap_x = Inches(0.35)
for index, (name, caption) in enumerate(shots):
    col = index % 3
    row = index // 3
    x = Inches(0.92) + (tile_w + tile_gap_x) * col
    y = Inches(1.5) + (tile_h + Inches(0.5)) * row
    picture(slide, make_tile(name), x, y, tile_w, tile_h)
    label = rect(slide, x, y + tile_h + Inches(0.06), tile_w, Inches(0.34), GREEN_DARK)
    text(slide, x, y + tile_h + Inches(0.06), tile_w, Inches(0.34), f'{index + 1}.  {caption}',
         size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ---------- Slide 7: Results, Future Scope & Conclusion ----------
slide = content_slide(7, 'Results, Future Scope & Conclusion', 'What we achieved and where it can go next')
half_w = Inches(4.0)
card(slide, Inches(0.55), Inches(1.55), half_w, Inches(2.6), 'Project Outcomes', [
    'All 8 requirements implemented',
    'Automated tests passing',
    'Deployable on Render from GitHub',
], size=16, spacing=12)
card(slide, Inches(0.55) + half_w + Inches(0.2), Inches(1.55), half_w, Inches(2.6), 'Benefits', [
    'Faster gate operations',
    'Accurate, rule-based charges',
    'Live occupancy for managers',
], size=16, spacing=12)
card(slide, Inches(0.55), Inches(4.3), half_w, Inches(2.55), 'Future Improvements', [
    'Number-plate recognition camera',
    'Online payment and receipts',
    'Reports and revenue analytics',
], accent=AMBER, size=16, spacing=12)
card(slide, Inches(0.55) + half_w + Inches(0.2), Inches(4.3), half_w, Inches(2.55), 'Conclusion', [
    'Python + Django solved a real parking problem',
    'Clean code: logic separated from templates',
], size=16, spacing=12)
thanks = rect(slide, Inches(9.0), Inches(1.55), Inches(3.75), Inches(5.3), GREEN_DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
thanks.adjustments[0] = 0.06
text(slide, Inches(9.0), Inches(2.6), Inches(3.75), Inches(1.0), 'Thank You!',
     size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
rect(slide, Inches(10.4), Inches(3.65), Inches(0.95), Inches(0.06), AMBER)
text(slide, Inches(9.2), Inches(3.95), Inches(3.35), Inches(1.6),
     'Questions & Viva\n\nSmart Parking Manager\nAlliance University',
     size=15, color=RGBColor(0xB9, 0xD9, 0xCB), align=PP_ALIGN.CENTER)

prs.save(OUT_PPTX)
print(f'Saved PPT: {OUT_PPTX} ({len(prs.slides)} slides)')


def make_video():
    """Build a short captioned slideshow MP4 from the screenshots."""
    frames_spec = [
        ('01_login.png', 'Login page'),
        ('02_signup.png', 'Create account'),
        ('03_parking_map.png', '2D parking map with floors'),
        ('04_entry_form.png', 'Click a free slot to enter a vehicle'),
        ('05_occupied_map.png', 'Occupied bay shown in amber'),
        ('06_exit_form.png', 'Exit and parking charges'),
        ('07_dashboard.png', 'Attendant dashboard'),
        ('08_manager_dashboard.png', 'Manager dashboard'),
        ('09_slots_table.png', 'Parking slots table'),
    ]
    try:
        font = ImageFont.truetype('arial.ttf', 36)
        small = ImageFont.truetype('arial.ttf', 24)
    except OSError:
        font = small = ImageFont.load_default()

    width, height = 1280, 720
    writer = imageio.get_writer(OUT_VIDEO, fps=1, codec='libx264', quality=8)
    for name, caption in frames_spec:
        path = ASSETS / name
        if not path.exists():
            continue
        image = Image.open(path).convert('RGB')
        canvas = Image.new('RGB', (width, height), (10, 61, 44))
        image.thumbnail((width, height - 70), Image.Resampling.LANCZOS)
        canvas.paste(image, ((width - image.width) // 2, (height - 70 - image.height) // 2))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((0, height - 70, width, height), fill=(15, 107, 76))
        draw.text((24, height - 50), caption, fill=(255, 255, 255), font=font)
        draw.text((24, 16), 'Smart Parking Manager — Demo', fill=(255, 255, 255), font=small)
        frame = np.asarray(canvas)
        for _ in range(3):
            writer.append_data(frame)
    writer.close()
    print(f'Saved video: {OUT_VIDEO}')


make_video()
