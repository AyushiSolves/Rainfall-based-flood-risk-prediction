import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

with open("results_summary.json", "r", encoding="utf-8") as f:
    res = json.load(f)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

# Clean, understated academic palette
WHITE = RGBColor(255, 255, 255)
NAVY = RGBColor(0, 32, 96)        # #002060 (MITS report navy)
CHARCOAL = RGBColor(31, 41, 55)   # #1F2937
MUTED = RGBColor(100, 116, 139)   # #64748B
RULE = RGBColor(203, 213, 225)    # #CBD5E1
HEADER_BG = RGBColor(241, 245, 249)

FONT = "Calibri"


def set_white_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def add_line(slide, x, y, w, h, color=RULE):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    rect.fill.solid()
    rect.fill.fore_color.rgb = color
    rect.line.fill.background()
    rect.shadow.inherit = False
    return rect


def add_slide_header(slide, title, slide_num):
    # Subtle thin institutional rule at top edge
    add_line(slide, 0, 0, 13.333, 0.06, NAVY)

    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.26), Inches(11.9), Inches(0.65))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT
    r.font.size = Pt(31)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # Thin divider beneath title
    add_line(slide, 0.7, 1.02, 11.93, 0.015, RULE)

    # Minimal footer
    ftb = slide.shapes.add_textbox(Inches(0.7), Inches(7.05), Inches(10.0), Inches(0.32))
    ftf = ftb.text_frame
    ftf.margin_left = ftf.margin_right = ftf.margin_top = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Ayushi Agrawal (BTCB25O1039)  ·  Group 5  ·  SIP30028, MITS Gwalior"
    fr.font.name = FONT
    fr.font.size = Pt(11)
    fr.font.color.rgb = MUTED

    ntb = slide.shapes.add_textbox(Inches(11.3), Inches(7.05), Inches(1.33), Inches(0.32))
    ntf = ntb.text_frame
    ntf.margin_left = ntf.margin_right = ntf.margin_top = ntf.margin_bottom = 0
    np_ = ntf.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    nr = np_.add_run()
    nr.text = f"{slide_num} / 6"
    nr.font.name = FONT
    nr.font.size = Pt(11)
    nr.font.color.rgb = MUTED


def add_bullets(slide, x, y, w, h, items, font_size=15, space_after=14):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.25
        if lead:
            r0 = p.add_run()
            r0.text = f"•  {lead}: "
            r0.font.name = FONT
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = CHARCOAL
        r1 = p.add_run()
        r1.text = body if lead else f"•  {body}"
        r1.font.name = FONT
        r1.font.size = Pt(font_size)
        r1.font.color.rgb = CHARCOAL
    return tb


def add_caption(slide, x, y, w, text, align=PP_ALIGN.CENTER, font_size=12.5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(font_size)
    r.font.italic = True
    r.font.color.rgb = MUTED


def set_cell_border(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        existing = tcPr.find(qn(f"a:{edge}"))
        if existing is not None:
            tcPr.remove(existing)
    for edge, spec in (("lnT", top), ("lnB", bottom)):
        ln = OxmlElement(f"a:{edge}")
        if spec is None:
            ln.set("w", "0")
            noFill = OxmlElement("a:noFill")
            ln.append(noFill)
        else:
            w_pt, hex_col = spec
            ln.set("w", str(int(w_pt * 12700)))
            solid = OxmlElement("a:solidFill")
            srgb = OxmlElement("a:srgbClr")
            srgb.set("val", hex_col)
            solid.append(srgb)
            ln.append(solid)
        tcPr.append(ln)
    for edge in ("lnL", "lnR"):
        ln = OxmlElement(f"a:{edge}")
        noFill = OxmlElement("a:noFill")
        ln.append(noFill)
        tcPr.append(ln)


# ==============================================================================
# SLIDE 1: TITLE SLIDE
# ==============================================================================
s1 = prs.slides.add_slide(blank)
set_white_bg(s1)
add_line(s1, 0, 0, 13.333, 0.12, NAVY)

course_tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.05), Inches(11.5), Inches(0.45))
ctf = course_tb.text_frame
ctf.margin_left = ctf.margin_top = 0
cp = ctf.paragraphs[0]
cr = cp.add_run()
cr.text = "SIP30028  |  Predictive Analytics & Modelling using Python"
cr.font.name = FONT
cr.font.size = Pt(17)
cr.font.bold = True
cr.font.color.rgb = MUTED

title_tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.72), Inches(11.5), Inches(2.05))
ttf = title_tb.text_frame
ttf.word_wrap = True
ttf.margin_left = ttf.margin_top = 0
tp1 = ttf.paragraphs[0]
tr1 = tp1.add_run()
tr1.text = "Rainfall-Based Flood Risk Prediction"
tr1.font.name = FONT
tr1.font.size = Pt(48)
tr1.font.bold = True
tr1.font.color.rgb = NAVY

tp2 = ttf.add_paragraph()
tp2.space_before = Pt(14)
tr2 = tp2.add_run()
tr2.text = "Next-Day Flood Forecasting & Rainfall Window Analysis in Central India"
tr2.font.name = FONT
tr2.font.size = Pt(22)
tr2.font.color.rgb = CHARCOAL

add_line(s1, 0.9, 4.15, 11.5, 0.02, RULE)

meta_left = [
    ("Presented by", "Ayushi Agrawal (BTCB25O1039)"),
    ("Project Group", "Group 5 (GRP-05)"),
]
meta_right = [
    ("Faculty Mentor", "Dr. Anurag Singh Tomar"),
    ("Institute & Date", "MITS Gwalior  |  18 December 2026"),
]

for col_x, entries in [(0.9, meta_left), (6.75, meta_right)]:
    mtb = s1.shapes.add_textbox(Inches(col_x), Inches(4.65), Inches(5.7), Inches(1.8))
    mtf = mtb.text_frame
    mtf.word_wrap = True
    mtf.margin_left = mtf.margin_top = 0
    for idx, (k, v) in enumerate(entries):
        p = mtf.paragraphs[0] if idx == 0 else mtf.add_paragraph()
        p.space_after = Pt(20)
        rk = p.add_run()
        rk.text = f"{k}:  "
        rk.font.name = FONT
        rk.font.size = Pt(17.5)
        rk.font.bold = True
        rk.font.color.rgb = MUTED
        rv = p.add_run()
        rv.text = v
        rv.font.name = FONT
        rv.font.size = Pt(18)
        rv.font.bold = (idx == 0 and col_x == 0.9)
        rv.font.color.rgb = NAVY if (idx == 0 and col_x == 0.9) else CHARCOAL


# ==============================================================================
# SLIDE 2: PROBLEM & DATASET
# ==============================================================================
s2 = prs.slides.add_slide(blank)
set_white_bg(s2)
add_slide_header(s2, "Problem Statement & Dataset", 2)

add_bullets(s2, 0.7, 1.45, 5.25, 5.2, [
    ("Goal", "Predict next-day flood risk from rainfall, weather, and basin features."),
    ("Sources", "INDOFLOODS river records (1981–2019) merged with NASA POWER daily weather."),
    ("Two-Part Scope", "873 flood events (Part A) and 41,625 monsoon days across 7 gauges (Part B)."),
    ("Class Imbalance", "95% of days are No flood; merging Low, Moderate, High into Flood yields 3 clear classes."),
], font_size=18, space_after=22)

s2.shapes.add_picture("chart_basin_overview.png", Inches(6.15), Inches(1.9), width=Inches(6.5))
add_caption(s2, 6.15, 4.75, 6.5, "Central India events across Godavari, Tapi, Narmada, and Mahi basins.")


# ==============================================================================
# SLIDE 3: PIPELINE & SETUP
# ==============================================================================
s3 = prs.slides.add_slide(blank)
set_white_bg(s3)
add_slide_header(s3, "Pipeline & Evaluation Setup", 3)

cols = [
    ("1. Data Merge", [
        "Jun–Oct monsoon days",
        "Rain (PRECTOTCORR)",
        "Temp (T2M) & RH2M",
    ]),
    ("2. Features (Day t)", [
        "Short: rain_t0, rain_t-1",
        "Windows: 3d, 7d, 15d",
        "Location + Basin (3)",
    ]),
    ("3. Time Split (80/20)", [
        "Train: 1981–2012",
        "Test: 2012–2019",
        "73 new flood onsets",
    ]),
    ("4. Models & Metrics", [
        "DT, RF, GradBoost",
        "Unweighted vs Balanced",
        "Macro-F1 & Onset Recall",
    ]),
]

for idx, (ctitle, clines) in enumerate(cols):
    cx = 0.7 + idx * 3.05
    if idx > 0:
        add_line(s3, cx - 0.16, 1.48, 0.012, 2.9, RULE)

    htb = s3.shapes.add_textbox(Inches(cx), Inches(1.48), Inches(2.85), Inches(0.45))
    htf = htb.text_frame
    htf.margin_left = htf.margin_top = 0
    hp = htf.paragraphs[0]
    hr = hp.add_run()
    hr.text = ctitle
    hr.font.name = FONT
    hr.font.size = Pt(19)
    hr.font.bold = True
    hr.font.color.rgb = NAVY

    add_bullets(s3, cx, 2.1, 2.85, 2.35, [(None, line) for line in clines], font_size=16, space_after=14)

add_line(s3, 0.7, 4.7, 11.93, 0.015, RULE)

add_bullets(s3, 0.7, 5.05, 11.93, 1.7, [
    ("Why Macro-F1?", "Predicting 'No flood' every day gives 96.0% accuracy on the test set with 0% flood recall."),
    ("Part A Baseline (873 Events)", "Pre-flood rainfall alone reaches 0.323 Macro-F1 (RF), motivating daily modeling in Part B."),
], font_size=17.5, space_after=16)


# ==============================================================================
# SLIDE 4: MODEL COMPARISON (PART B)
# ==============================================================================
s4 = prs.slides.add_slide(blank)
set_white_bg(s4)
add_slide_header(s4, "Model Results (Part B, 3-Class)", 4)

s4.shapes.add_picture("chart_models.png", Inches(0.65), Inches(1.85), width=Inches(6.85))
add_caption(s4, 0.65, 4.82, 6.85, "3-class merging nearly doubles Macro-F1; class balancing boosts onset detection.")

rows_data = [
    ["Model", "Macro-F1", "Sev Rec", "Onset Rec"],
    ["Decision Tree", "0.366", "40.4%", "93.2%"],
    ["Random Forest", "0.483", "48.7%", "56.2%"],
    ["GB (Unweighted)", "0.483", "33.9%", "27.4%"],
    ["GB (Balanced)", "0.397", "53.9%", "95.9%"],
]

tbl_shape = s4.shapes.add_table(len(rows_data), 4, Inches(7.72), Inches(1.48), Inches(4.95), Inches(2.85))
tbl = tbl_shape.table
for i, w in enumerate([Inches(1.9), Inches(1.0), Inches(1.0), Inches(1.05)]):
    tbl.columns[i].width = w

for r_i, row in enumerate(rows_data):
    for c_i, val in enumerate(row):
        cell = tbl.cell(r_i, c_i)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = HEADER_BG if r_i == 0 else WHITE
        if r_i == 0:
            set_cell_border(cell, top=(1.2, "002060"), bottom=(1.2, "002060"))
        elif r_i == len(rows_data) - 1:
            set_cell_border(cell, bottom=(1.2, "002060"))
        else:
            set_cell_border(cell, bottom=(0.5, "CBD5E1"))

        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
        run = p.add_run()
        run.text = val
        run.font.name = FONT
        run.font.size = Pt(14)
        run.font.bold = (r_i == 0 or r_i == 2)
        run.font.color.rgb = NAVY if r_i == 0 else CHARCOAL

add_bullets(s4, 7.72, 4.65, 4.95, 2.1, [
    ("Best Balance", "Random Forest leads Macro-F1 (0.483) with 18.9% Severe precision."),
    ("Early Warning", "Balanced GB catches 70 of 73 new flood starts (95.9% recall)."),
], font_size=16.5, space_after=16)


# ==============================================================================
# SLIDE 5: RAINFALL WINDOWS & KEY DRIVERS
# ==============================================================================
s5 = prs.slides.add_slide(blank)
set_white_bg(s5)
add_slide_header(s5, "Rainfall Windows & Key Drivers", 5)

s5.shapes.add_picture("chart_windows.png", Inches(0.7), Inches(1.38), width=Inches(5.85))
add_bullets(s5, 0.7, 5.05, 5.85, 1.6, [
    ("Multi-day rain wins", "RF Macro-F1 rises steadily from 0.454 (1-day) to 0.483 (all windows)."),
], font_size=16.5, space_after=10)

s5.shapes.add_picture("chart_importance.png", Inches(6.8), Inches(1.38), width=Inches(5.85))
add_bullets(s5, 6.8, 5.05, 5.85, 1.6, [
    ("Top drivers", "Humidity RH2M (15.1%) and 7d–15d rain lead; Basin lifts RF onset recall to 56.2%."),
], font_size=16.5, space_after=10)


# ==============================================================================
# SLIDE 6: ERRORS, LIMITATIONS & CONCLUSION
# ==============================================================================
s6 = prs.slides.add_slide(blank)
set_white_bg(s6)
add_slide_header(s6, "Errors, Limitations & Conclusion", 6)

s6.shapes.add_picture("chart_confusion_3class.png", Inches(0.7), Inches(1.35), width=Inches(5.15))
add_caption(s6, 0.7, 5.75, 5.15, "RF catches 112/230 Severe days; 446 No-flood days are false alarms.")

add_bullets(s6, 6.15, 1.48, 6.48, 5.1, [
    ("Missing Daily Gauge", "INDOFLOODS lacks yesterday's water level (river_gauge_lag1), limiting precision."),
    ("Coarse Weather Grid", "0.5° NASA POWER grid averages out localized monsoon cloudbursts."),
    ("Key Finding", "Multi-day rain (1d–15d), RH2M, and Basin deliver strong flood onset warning."),
    ("Next Step", "Integrate daily CWC river levels and 0.25° IMD rainfall to reduce false alarms."),
], font_size=18, space_after=22)

prs.save("Group5_Flood_Risk_Ayushi.pptx")
print("Saved Group5_Flood_Risk_Ayushi.pptx")
