"""Generate a 7-slide PowerPoint for Smart Parking Manager."""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

GREEN = RGBColor(0x0F, 0x6B, 0x4C)
GREEN_DARK = RGBColor(0x0A, 0x4D, 0x37)
INK = RGBColor(0x1C, 0x24, 0x20)
MUTED = RGBColor(0x5C, 0x6B, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xF3, 0xF1, 0xEC)
LIGHT_GREEN = RGBColor(0xE7, 0xF4, 0xEE)


def set_run(run, size=18, bold=False, color=INK, font='Calibri'):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_bg(slide, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    sp_tree = slide.shapes._spTree
    sp = shape._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def add_bar(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    size=18,
    bold=False,
    color=INK,
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)
    return box


def add_bullets(slide, left, top, width, height, items, size=20, color=INK):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.level = 0
        p.space_after = Pt(10)
        run = p.add_run()
        run.text = '•  ' + item
        set_run(run, size=size, color=color)
    return box


def title_slide(title, subtitle_lines):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, CREAM)
    add_bar(slide, 0, 0, Inches(0.35), prs.slide_height, GREEN)
    add_bar(slide, 0, Inches(6.9), prs.slide_width, Inches(0.6), GREEN_DARK)
    add_text(
        slide,
        Inches(0.9),
        Inches(1.6),
        Inches(11.5),
        Inches(1.2),
        title,
        size=40,
        bold=True,
        color=GREEN_DARK,
    )
    y = 3.0
    for line in subtitle_lines:
        add_text(
            slide,
            Inches(0.9),
            Inches(y),
            Inches(11.5),
            Inches(0.45),
            line,
            size=20,
            color=MUTED,
        )
        y += 0.45
    add_text(
        slide,
        Inches(0.9),
        Inches(7.05),
        Inches(11.5),
        Inches(0.35),
        'Alliance School of Advance Computing  ·  E1CAB603  ·  Mastering Python',
        size=14,
        color=WHITE,
    )


def content_slide(title, bullets, footer_note=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, WHITE)
    add_bar(slide, 0, 0, prs.slide_width, Inches(1.15), GREEN)
    add_text(
        slide,
        Inches(0.7),
        Inches(0.35),
        Inches(12),
        Inches(0.6),
        title,
        size=28,
        bold=True,
        color=WHITE,
    )
    add_bullets(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(5.0), bullets, size=22)
    add_bar(slide, 0, Inches(7.15), prs.slide_width, Inches(0.35), LIGHT_GREEN)
    if footer_note:
        add_text(
            slide,
            Inches(0.7),
            Inches(7.18),
            Inches(12),
            Inches(0.28),
            footer_note,
            size=12,
            color=MUTED,
        )


title_slide(
    'Smart Parking Manager',
    [
        'A Django + SQLite web application for shopping-mall parking',
        'Interactive multi-floor 2D parking map with role-based access',
        'Submitted as part of Mastering Python: From Basics to Advanced',
    ],
)

content_slide(
    '1. Problem Statement & Objective',
    [
        'Shopping malls need a simple system to manage car and bike parking.',
        'Manual tracking leads to errors, duplicate entries, and unclear billing.',
        'Objective: build a secure web app for Attendants and Mall Managers.',
        'Support vehicle entry/exit, automatic slot allotment, and fee calculation.',
        'Show a clear 2D floor map of available vs occupied parking bays.',
    ],
    'Marks focus: working application + presentation + viva',
)

content_slide(
    '2. Users, Roles & Security',
    [
        'Two roles: Attendant (operations) and Mall Manager (monitoring only).',
        'Login with username and password; wrong details show an error message.',
        'Account lockout after 3 consecutive failed login attempts.',
        'Session-based access: only logged-in users can open app pages.',
        'Logout ends the session; Manager cannot perform entry or exit actions.',
        'After login, every user is redirected to the Parking Map.',
    ],
)

content_slide(
    '3. Key Features – Parking Map & Operations',
    [
        'Multi-floor 2D map: Basement 1, Basement 2, and Ground Floor.',
        'Green bays = Available; Amber bays = Occupied (with vehicle number).',
        'Click a free slot → entry form (vehicle number + type) for that bay.',
        'Click an occupied slot → exit form with fee calculation.',
        'Validations: no duplicate parked vehicle; refuse entry when type is full.',
        'Auto-entry option still allots the first free slot of the chosen type.',
    ],
)

content_slide(
    '4. Technology & Architecture',
    [
        'Backend: Python Django (MVT) with clean Views / Models / Templates.',
        'Database: SQLite – ParkingSlot, ParkingSession, UserProfile.',
        'Frontend: HTML templates + CSS for interactive floor map UI.',
        'Auth & roles: Django auth + custom UserProfile (Attendant / Manager).',
        'Deployment-ready: Gunicorn + WhiteNoise; hostable on Render.',
        'Separation of concerns: business logic in Python, UI in templates.',
    ],
)

content_slide(
    '5. Vehicle Exit & Billing Logic',
    [
        'Attendant enters exit time manually (helps test long stays).',
        'Fee: Rs. 20 for the first hour.',
        'Rs. 10 for every additional hour.',
        'Part of an hour is charged as a full hour.',
        'Maximum charge capped at Rs. 100.',
        'On exit, the slot is freed and the session is closed with the fee saved.',
    ],
)

content_slide(
    '6. Demo Accounts, Deployment & Conclusion',
    [
        'Attendant login: attendant / attend123',
        'Manager login: manager / manage123',
        'Local run: pip install -r requirements.txt → migrate → setup_parking → runserver',
        'GitHub: UserNitin/Smart-Parking-Managment — ready for Render deploy.',
        'Conclusion: secure, role-based parking system with visual floor map and billing.',
        'Thank you — Questions welcome (Viva).',
    ],
    'Smart Parking Manager  ·  Django + SQLite  ·  Alliance University',
)

out = 'Smart_Parking_Manager_Presentation.pptx'
prs.save(out)
print(f'Saved {out} with {len(prs.slides)} slides')
