"""Generate a polished 7-slide PPT + short demo video with app screenshots."""

from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'presentation_assets'
OUT_PPTX = ROOT / 'Smart_Parking_Manager_Presentation.pptx'
OUT_VIDEO = ASSETS / 'Smart_Parking_Demo.mp4'

GREEN = RGBColor(0x0F, 0x6B, 0x4C)
GREEN_DARK = RGBColor(0x0A, 0x4D, 0x37)
INK = RGBColor(0x1C, 0x24, 0x20)
MUTED = RGBColor(0x5C, 0x6B, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xF3, 0xF1, 0xEC)
LIGHT = RGBColor(0xE7, 0xF4, 0xEE)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def set_run(run, size=18, bold=False, color=INK):
    run.font.name = 'Calibri'
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_bg(slide, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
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


def add_text(slide, left, top, width, height, text, size=18, bold=False, color=INK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)
    return box


def add_bullets(slide, left, top, width, height, items, size=18):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        run = p.add_run()
        run.text = '•  ' + item
        set_run(run, size=size, color=INK)


def add_image(slide, path, left, top, width=None, height=None):
    if not Path(path).exists():
        return None
    kwargs = {'image_file': str(path), 'left': left, 'top': top}
    if width is not None:
        kwargs['width'] = width
    if height is not None:
        kwargs['height'] = height
    return slide.shapes.add_picture(**kwargs)


def header(slide, title):
    add_bg(slide, WHITE)
    add_bar(slide, 0, 0, prs.slide_width, Inches(1.05), GREEN)
    add_text(slide, Inches(0.55), Inches(0.28), Inches(12), Inches(0.55), title, size=26, bold=True, color=WHITE)
    add_bar(slide, 0, Inches(7.2), prs.slide_width, Inches(0.3), LIGHT)


# ---- Slide 1: Title with login screenshot ----
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, CREAM)
add_bar(slide, 0, 0, Inches(0.28), prs.slide_height, GREEN)
add_bar(slide, 0, Inches(6.95), prs.slide_width, Inches(0.55), GREEN_DARK)
add_text(slide, Inches(0.7), Inches(1.2), Inches(6.2), Inches(1.1),
         'Smart Parking Manager', size=36, bold=True, color=GREEN_DARK)
add_text(slide, Inches(0.7), Inches(2.4), Inches(6.2), Inches(1.6),
         'Django + SQLite web app with multi-floor 2D parking map, secure login, account signup, and automated billing.',
         size=18, color=MUTED)
add_text(slide, Inches(0.7), Inches(4.3), Inches(6.2), Inches(1.2),
         'Alliance School of Advance Computing\nE1CAB603 · Mastering Python',
         size=16, color=INK)
add_text(slide, Inches(0.7), Inches(7.08), Inches(12), Inches(0.3),
         'Project Presentation', size=13, color=WHITE)
add_image(slide, ASSETS / '01_login.png', Inches(7.2), Inches(1.15), width=Inches(5.6))

# ---- Slide 2: Problem + signup ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '1. Problem, Objective & Create Account')
add_bullets(slide, Inches(0.55), Inches(1.3), Inches(6.0), Inches(5.2), [
    'Mall parking needs secure digital tracking for cars and bikes.',
    'Goal: entry/exit, slot allotment, billing, and live map status.',
    'Users can Create Account (Attendant or Manager) then login.',
    'No demo passwords shown on the login screen.',
    'After login, users land on the interactive Parking Map.',
], size=17)
add_image(slide, ASSETS / '02_signup.png', Inches(6.9), Inches(1.25), width=Inches(5.9))

# ---- Slide 3: Roles & security ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '2. Roles, Security & Dashboard')
add_bullets(slide, Inches(0.55), Inches(1.3), Inches(5.8), Inches(5.2), [
    'Attendant: park / exit vehicles on the map.',
    'Mall Manager: view-only monitoring.',
    'Wrong password shows an error message.',
    'Lockout after 3 failed login attempts.',
    'Session required for all pages; Logout ends session.',
], size=18)
add_image(slide, ASSETS / '07_dashboard.png', Inches(6.6), Inches(1.2), width=Inches(6.3))

# ---- Slide 4: Map feature ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '3. Interactive 2D Multi-Floor Parking Map')
add_bullets(slide, Inches(0.55), Inches(1.25), Inches(4.6), Inches(5.0), [
    'Floors: Basement 1, Basement 2, Ground.',
    'Green = Available, Amber = Occupied.',
    'Click free bay → entry form for that slot.',
    'Click occupied bay → exit + billing form.',
    'Live free / busy counts per floor.',
], size=17)
add_image(slide, ASSETS / '03_parking_map.png', Inches(5.3), Inches(1.15), width=Inches(7.6))

# ---- Slide 5: Entry / Exit screenshots ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '4. Vehicle Entry & Exit Workflow')
add_text(slide, Inches(0.55), Inches(1.2), Inches(6), Inches(0.35), 'Click slot → fill details → confirm', size=16, bold=True, color=GREEN_DARK)
add_image(slide, ASSETS / '04_entry_form.png', Inches(0.4), Inches(1.6), width=Inches(6.2))
add_image(slide, ASSETS / '06_exit_form.png', Inches(6.8), Inches(1.6), width=Inches(6.2))

# ---- Slide 6: Billing + occupied map ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '5. Billing Rules & Occupied Status')
add_bullets(slide, Inches(0.55), Inches(1.25), Inches(5.4), Inches(5.0), [
    'Rs. 20 for the first hour.',
    'Rs. 10 for every additional hour.',
    'Part hours count as full hours.',
    'Maximum charge capped at Rs. 100.',
    'Exit frees the slot and saves the fee.',
    'Tech: Django MVT + SQLite + Gunicorn/Render.',
], size=17)
add_image(slide, ASSETS / '05_occupied_map.png', Inches(6.2), Inches(1.2), width=Inches(6.7))

# ---- Slide 7: Demo video note + conclusion ----
header(slide := prs.slides.add_slide(prs.slide_layouts[6]), '6. Demo Video, Deploy & Conclusion')
add_bullets(slide, Inches(0.55), Inches(1.25), Inches(6.3), Inches(5.2), [
    'Demo video file: presentation_assets/Smart_Parking_Demo.mp4',
    'Insert into PowerPoint: Insert → Video → This Device.',
    'GitHub push auto-deploys on Render when Auto-Deploy = Yes.',
    'Create account → Login → Map → Entry/Exit → Billing.',
    'Secure, visual, and easy to demonstrate for viva.',
    'Thank you — Questions welcome.',
], size=17)
add_image(slide, ASSETS / '01_login.png', Inches(7.2), Inches(1.3), width=Inches(5.6))
add_text(slide, Inches(0.55), Inches(7.22), Inches(12), Inches(0.25),
         'Smart Parking Manager · Django + SQLite · Alliance University', size=11, color=MUTED)

prs.save(OUT_PPTX)
print(f'Saved PPT: {OUT_PPTX}')


def make_video():
    """Build a short slideshow MP4 from screenshots with captions."""
    frames_spec = [
        ('01_login.png', 'Login — create account link (no demo passwords)'),
        ('02_signup.png', 'Create Account — choose Attendant or Manager'),
        ('03_parking_map.png', '2D Parking Map — floors & availability'),
        ('04_entry_form.png', 'Click free slot — enter vehicle details'),
        ('05_occupied_map.png', 'Occupied bay shown in amber'),
        ('06_exit_form.png', 'Click occupied slot — exit & billing'),
        ('07_dashboard.png', 'Attendant dashboard overview'),
    ]

    try:
        font = ImageFont.truetype('arial.ttf', 36)
        small = ImageFont.truetype('arial.ttf', 24)
    except OSError:
        font = ImageFont.load_default()
        small = font

    target_w, target_h = 1280, 720
    writer = imageio.get_writer(OUT_VIDEO, fps=1, codec='libx264', quality=8)
    for name, caption in frames_spec:
        path = ASSETS / name
        if not path.exists():
            continue
        img = Image.open(path).convert('RGB')
        # Fit into 1280x720 canvas
        canvas = Image.new('RGB', (target_w, target_h), (15, 107, 76))
        img.thumbnail((target_w, target_h - 70), Image.Resampling.LANCZOS)
        x = (target_w - img.width) // 2
        y = (target_h - 70 - img.height) // 2
        canvas.paste(img, (x, y))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((0, target_h - 70, target_w, target_h), fill=(10, 77, 55))
        draw.text((24, target_h - 48), caption, fill=(255, 255, 255), font=font)
        draw.text((24, 16), 'Smart Parking Manager — Demo', fill=(255, 255, 255), font=small)
        # Hold each slide ~2.5s at 1 fps by repeating frames
        arr = np.asarray(canvas)
        for _ in range(3):
            writer.append_data(arr)
    writer.close()
    print(f'Saved video: {OUT_VIDEO}')


make_video()
print('Done.')
