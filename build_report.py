import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

SAMPLE_PATH = r"C:\Users\ayushi\OpenBot\Shared\Transfers\b6c286ab-4b42-4997-9cad-c4079f70352d\SIP Report Sample.docx"
OUT_DOCX = r"C:\Users\ayushi\OpenBot\Shared\FloodRisk_GRP05\Ayushi_Agrawal_SIP_Report_GRP05.docx"
IMG_DIR = r"C:\Users\ayushi\OpenBot\Shared\FloodRisk_GRP05"

# Exact page numbers populated after PDF inspection pass
TOC_PAGE_NUMS = ["3", "6", "7", "8", "9", "12", "17", "18", "19", "20"]

doc = docx.Document(SAMPLE_PATH)

# ------------------------------------------------------------------
# 1. Update Front Matter (Cover Page, Declaration, Certificate)
# ------------------------------------------------------------------
def replace_para_text(p, new_text, bold=None, size=None, color=None, font_name=None, align=None):
    r0 = p.runs[0] if p.runs else None
    b = r0.bold if (bold is None and r0) else bold
    sz = r0.font.size if (size is None and r0) else (Pt(size) if size else None)
    fn = r0.font.name if (font_name is None and r0) else font_name
    col = r0.font.color.rgb if (color is None and r0 and r0.font.color) else color
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    nr = p.add_run(new_text)
    if b is not None:
        nr.bold = b
    if sz is not None:
        nr.font.size = sz
    if fn is not None:
        nr.font.name = fn
    if col is not None:
        nr.font.color.rgb = col
    if align is not None:
        p.alignment = align

ps = doc.paragraphs
replace_para_text(ps[0], "Rainfall-Based Flood Risk Prediction", bold=True, size=20)
replace_para_text(ps[5], "Predictive Analytics and Modelling using Python", bold=True, size=14)
replace_para_text(ps[7], "Ayushi Agrawal", bold=True, size=14)
replace_para_text(ps[8], "Enrollment No.: BTCB25O1039  |  Group 5 (GRP-05)", bold=True, size=13)
replace_para_text(ps[10], "Dr. Anurag Singh Tomar", bold=True, size=16)
replace_para_text(ps[11], "Faculty Mentor", bold=True, size=14)
replace_para_text(ps[12], "Centre for Artificial Intelligence", bold=True, size=14)
replace_para_text(ps[17], "NAAC ACCREDITED WITH A++ GRADE", bold=True, size=10)
replace_para_text(ps[18], "December 2026", bold=True, size=14)

replace_para_text(
    ps[20],
    'I hereby declare that the SIP Report entitled "Rainfall-Based Flood Risk Prediction" is my original work, '
    'carried out as part of the Skill Internship Program (SIP30028) under the supervision and guidance of '
    'Dr. Anurag Singh Tomar, Centre for Artificial Intelligence, during December 2026.',
    bold=False, size=12, font_name="Times New Roman", align=WD_ALIGN_PARAGRAPH.JUSTIFY
)
replace_para_text(
    ps[22],
    'The SIP Report submitted by me is a record of bona fide work carried out by me. I further declare that '
    'this report has not been submitted earlier, either in part or in full, for the award of any degree or '
    'diploma at this institute or at any other university.',
    bold=False, size=12, font_name="Times New Roman", align=WD_ALIGN_PARAGRAPH.JUSTIFY
)
replace_para_text(ps[24], "Ayushi Agrawal", bold=True, size=12, font_name="Times New Roman", align=WD_ALIGN_PARAGRAPH.RIGHT)
replace_para_text(ps[25], "BTCB25O1039", bold=True, size=12, font_name="Times New Roman", align=WD_ALIGN_PARAGRAPH.RIGHT)
replace_para_text(ps[26], "Date: 18 December 2026", bold=True, size=12, font_name="Times New Roman")
replace_para_text(
    ps[28],
    "This is to certify that the above statement made by the candidate is correct to the best of my knowledge and belief.",
    bold=False, size=12, font_name="Times New Roman", align=WD_ALIGN_PARAGRAPH.JUSTIFY
)

t0 = doc.tables[0]
c_right = t0.cell(0, 1)
c_right.text = ""
p_gb = c_right.paragraphs[0]
p_gb.alignment = WD_ALIGN_PARAGRAPH.LEFT
r_gb = p_gb.add_run("Guided By:\n\n\nDr. Anurag Singh Tomar\nFaculty Mentor, Centre for AI\nMITS, Gwalior")
r_gb.font.name = "Times New Roman"
r_gb.font.size = Pt(12)
r_gb.bold = True

# ------------------------------------------------------------------
# 2. Remove old placeholder chapters (keep Table 1 intact)
# ------------------------------------------------------------------
body = doc.element.body
tbl1_el = doc.tables[1]._tbl
idx_after_tbl1 = list(body).index(tbl1_el) + 1
for el in list(body)[idx_after_tbl1:]:
    if el.tag.endswith("sectPr"):
        continue
    body.remove(el)

NAVY = RGBColor(0, 32, 96)
INK = RGBColor(20, 20, 20)
MUTED = RGBColor(80, 90, 105)

def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_cell_margins(cell, top=75, bottom=75, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_chapter_heading(title_text, page_break=True):
    p = doc.add_paragraph(style="NP_Chapter Title")
    p.paragraph_format.page_break_before = page_break
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title_text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.bold = True
    r.font.color.rgb = NAVY
    return p

def add_subheading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.bold = True
    r.font.color.rgb = NAVY
    return p

def add_body(text, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = INK
    return p

def add_bullet(lead, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.34)
    p.paragraph_format.first_line_indent = Inches(-0.17)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    rb = p.add_run("• ")
    rb.font.name = "Times New Roman"
    rb.font.size = Pt(11.5)
    rb.bold = True
    rb.font.color.rgb = NAVY
    if lead:
        r0 = p.add_run(lead + ": ")
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(11.5)
        r0.bold = True
        r0.font.color.rgb = INK
    r1 = p.add_run(text)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = INK
    return p

def add_equation(eq_text, eq_num, desc=None):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Inches(5.55)
    c1.width = Inches(0.72)
    for c in (c0, c1):
        set_cell_shading(c, "F4F7FA")
        set_cell_margins(c, top=70, bottom=70, left=110, right=110)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run(eq_text)
    r0.font.name = "Cambria Math"
    r0.font.size = Pt(10.5)
    r0.font.color.rgb = INK

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(f"({eq_num})")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.bold = True
    r1.font.color.rgb = NAVY

    if desc:
        dp = doc.add_paragraph()
        dp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        dp.paragraph_format.space_before = Pt(3)
        dp.paragraph_format.space_after = Pt(6)
        dr = dp.add_run(desc)
        dr.font.name = "Times New Roman"
        dr.font.size = Pt(11)
        dr.italic = True
        dr.font.color.rgb = MUTED

def add_table_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.5)
    r.italic = True
    r.font.color.rgb = MUTED

def add_styled_table(headers, rows, col_widths, highlight_row=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.style = "Table Grid"
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.width = Inches(col_widths[c_i])
        set_cell_shading(cell, "002060")
        set_cell_margins(cell, top=65, bottom=65, left=75, right=75)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_i == 0 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i + 1, c_i)
            cell.width = Inches(col_widths[c_i])
            if highlight_row is not None and r_i == highlight_row:
                set_cell_shading(cell, "E8F5E9")
            elif r_i % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            set_cell_margins(cell, top=42, bottom=42, left=75, right=75)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            r.bold = (highlight_row is not None and r_i == highlight_row)
            r.font.color.rgb = INK
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)
    sr = sp.add_run("")
    sr.font.size = Pt(2)

def add_figure(img_name, caption_text, width_in=5.8):
    img_path = os.path.join(IMG_DIR, img_name)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run()
    r.add_picture(img_path, width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after = Pt(8)
    cr = cp.add_run(caption_text)
    cr.font.name = "Times New Roman"
    cr.font.size = Pt(10.5)
    cr.italic = True
    cr.font.color.rgb = MUTED

# ------------------------------------------------------------------
# CHAPTER 1: INTRODUCTION
# ------------------------------------------------------------------
add_chapter_heading("Chapter 1: Introduction", page_break=True)

add_subheading("1.1 Overview and Problem Context")
add_body(
    "Seasonal river flooding during the Indian southwest monsoon (June to October) causes recurring loss of property, "
    "standing crops, and rural road connectivity across Central India, particularly in the Godavari, Tapi, and Narmada basins. "
    "Early in the monsoon season, dry soil absorbs moderate rain without overflowing river banks. After several wet days saturate "
    "the catchment, however, even an average storm can push river heights past Central Water Commission (CWC) warning and danger marks "
    "within 24 hours. Many gauging stations maintain logs of past flood dates and peak heights, yet they lack continuous daily water-level "
    "sensors wired into automated alert systems. Forecasting tomorrow's flood risk using only historical rainfall, surface weather, "
    "and river basin location is therefore both urgent and practically valuable."
)
add_body(
    "This Skill Internship Program (SIP30028) mini-project develops and evaluates a Python-based predictive analytics pipeline "
    "for rainfall-based flood risk prediction using two real datasets: INDOFLOODS (873 Central India flood events with catchment metadata) "
    "and NASA POWER Agroclimatology daily weather records (merged into 41,625 monsoon day observations across 7 gauges from 1981 to 2019). "
    "Even a 24-hour advance alert gives district teams and riverside residents time to clear low-lying bridges, shift livestock, and "
    "prepare shelters."
)

add_subheading("1.2 Disadvantages of Existing Solutions")
add_body("Conventional flood prediction methods face three clear limitations when applied to regional Indian basins:")
add_bullet(
    "Heavy Data Requirements of Physical Hydraulic Models",
    "Physics-based river routing models need detailed channel cross-sections, upstream dam release schedules, and hourly discharge readings. "
    "Publicly curated databases such as INDOFLOODS record flood event peaks and catchment descriptors rather than continuous daily water heights, "
    "which prevents full hydraulic simulation at many stations."
)
add_bullet(
    "Blindness of Single-Day Rainfall Rules",
    "Threshold alerts that inspect only today's rainfall miss soil saturation built up over previous days. A 50 mm storm on dry June soil "
    "seldom triggers danger levels, while the same 50 mm following ten rainy days in August can submerge nearby plains."
)
add_bullet(
    "The 96% Accuracy Trap in Imbalanced Classifiers",
    "Across monsoon months, roughly 95% of days are non-flood days. Standard classifiers trained without class balancing reach 94% to 96% "
    "accuracy simply by predicting 'No flood' almost every day, missing most new flood starts when they begin."
)

add_subheading("1.3 Related Literature and Background")
add_body(
    "Over the past decade, flood modeling has moved from static terrain maps toward dynamic weather-driven machine learning. "
    "In 2015, Tehrany and colleagues applied GIS-based Support Vector Machines with multiple kernels to map flood-prone zones from slope and land cover, "
    "producing useful spatial risk maps that nonetheless stay fixed over time and cannot issue day-by-day warnings. "
    "Reviewing broader ML flood literature in Water, Mosavi et al. (2018) noted that single Decision Trees are easy to read but unstable on noisy storm data, "
    "recommending ensemble and hybrid learners instead. In the same year, Kratzert et al. (2018) showed that Long Short-Term Memory (LSTM) networks capture "
    "multi-day runoff memory from weather sequences, though LSTMs require continuous daily discharge records that event-only archives lack."
)
add_body(
    "Later work examined Indian weather inputs and tree ensembles directly. Sankaranarayanan et al. (2020) trained deep neural networks on temperature "
    "and rainfall indicators for Indian flood prediction, while Chen et al. (2020) showed that Random Forest handles non-linear environmental interactions "
    "more reliably than single trees. Most recently, Kuntla and Saharia (2025) released the INDOFLOODS database with standardized warning/danger thresholds "
    "and catchment attributes across India. Still, converting event-only flood logs into a next-day daily forecast with NASA POWER weather and testing "
    "how multi-day rainfall windows (1d, 3d, 7d, 15d) plus balanced weights affect new flood onset detection remained open."
)

add_table_caption("Table 1.1: Summary of key flood prediction studies and remaining gaps.")
add_styled_table(
    headers=["Year", "Study & Method", "Key Contribution", "Remaining Limitation"],
    rows=[
        ["2015", "Tehrany et al. (GIS + Kernel SVM)", "Mapped flood-prone terrain using spatial factors", "Static susceptibility map; no daily forecast"],
        ["2018", "Mosavi et al. (ML Review, Water)", "Compared DT, ANN, and ensemble flood models", "Single trees show high variance; favors hybrids"],
        ["2018", "Kratzert et al. (LSTM Runoff, HESS)", "Learned multi-day storage via sequence memory", "Needs continuous daily discharge records"],
        ["2020", "Sankaranarayanan et al. (DNN, India)", "Classified Indian floods from weather features", "Low interpretability; sensitive to class imbalance"],
        ["2020", "Chen et al. (Tree Ensembles, STOTEN)", "Demonstrated Random Forest stability over single trees", "Focused on spatial mapping without window ablation"],
        ["2025", "Kuntla & Saharia (INDOFLOODS)", "Standardized Indian flood events and catchment traits", "Event peaks only; no daily next-day window study"],
    ],
    col_widths=[0.60, 1.85, 2.00, 2.00]
)

add_subheading("1.4 Proposed Approach Summary")
add_body(
    "To solve these gaps without daily river-level sensors, this project pairs INDOFLOODS event logs with 39 years of daily satellite-derived weather "
    "from NASA POWER. Every feature vector uses strictly causal weather up to day t (1-day, 3-day, 7-day, and 15-day cumulative rain, temperature T2M, "
    "relative humidity RH2M, coordinates, and one-hot river Basin) to predict flood risk on day t+1. Sparse intermediate severity levels (Low, Moderate, High) "
    "are tested both separately (5-class) and merged (3-class: No flood, Flood, Severe), while inverse-frequency balancing and strict chronological validation "
    "(1981-2012 train, 2012-2019 test) measure real skill using Macro-F1 and New Flood Onset Recall."
)

# ------------------------------------------------------------------
# CHAPTER 2: OBJECTIVES OF THE SIP
# ------------------------------------------------------------------
add_chapter_heading("Chapter 2: Objectives of the SIP", page_break=True)

add_body(
    "The Skill Internship Program module on 'Predictive Analytics and Modelling using Python' (SIP30028), offered by the Centre for Artificial Intelligence "
    "under Dr. Anurag Singh Tomar, was designed to bridge Python programming fundamentals with real-world machine learning pipelines. The objectives of "
    "the internship combine the core curriculum goals with the specific technical targets of Group 5 (GRP-05):"
)

add_subheading("2.1 Module Curriculum Objectives")
add_bullet("Predictive Analytics Workflow", "Understand the complete predictive modeling lifecycle from problem framing and data acquisition to preprocessing, modeling, and evaluation.")
add_bullet("Supervised Learning Methods", "Implement regression, classification, tree-based models, and time-series feature engineering in Python using pandas, NumPy, and scikit-learn.")
add_bullet("Honest Model Evaluation", "Select and interpret industry-standard evaluation metrics beyond simple accuracy, especially on skewed real-world datasets.")
add_bullet("End-to-End Pipeline & Communication", "Build a reproducible Python/Colab pipeline on real data and present clear findings through a technical report, poster, and presentation.")

add_subheading("2.2 Project-Specific Objectives (Group 5: Flood Risk Prediction)")
add_bullet("Dual-Track Flood Modeling", "Evaluate both event-level flood severity classification (Part A: 873 Central India events across 4 severity classes) and daily next-day monsoon forecasting (Part B: 41,625 daily rows across 7 gauges).")
add_bullet("Multi-Day Rainfall Feature Engineering", "Fetch daily precipitation, temperature, and humidity from the NASA POWER API and build strictly causal lagged (t0, t-1) and cumulative (3-day, 7-day, 15-day) rainfall features alongside geographic Basin indicators.")
add_bullet("Class Imbalance & Severity Merging Study", "Quantify why 5-class daily prediction collapses on sparse tiers and evaluate merging Low, Moderate, and High into a 3-class formulation (No flood, Flood, Severe).")
add_bullet("Model & Window Benchmarking", "Compare Decision Tree, Random Forest, unweighted Gradient Boosting, and sample-weighted Gradient Boosting on Macro-F1, Severe Recall/Precision, and New Flood Onset Recall, and isolate the contribution of each rainfall time window.")

# ------------------------------------------------------------------
# CHAPTER 3: TOOLS, SOFTWARE, AND TECHNOLOGIES USED
# ------------------------------------------------------------------
add_chapter_heading("Chapter 3: Tools, Software, and Technologies Used", page_break=True)

add_body(
    "This internship project is entirely software- and data-driven and does not rely on any external hardware kit or physical sensor board. "
    "All data ingestion, feature engineering, model training, validation, and visualization were carried out in Python using open-source scientific libraries "
    "and public hydro-meteorological data sources."
)

add_table_caption("Table 3.1: Software stack, machine learning libraries, and datasets used in the project.")
add_styled_table(
    headers=["Category", "Tool / Resource", "Specific Role in the Project"],
    rows=[
        ["Language & IDE", "Python 3.12 / Google Colab", "Reproducible notebook execution with Drive mounting for CSVs"],
        ["Data Processing", "pandas & NumPy", "CSV cleaning, station filtering, -999 handling, rolling windows"],
        ["Weather API", "requests + NASA POWER API", "Fetching daily PRECTOTCORR, T2M, and RH2M (1981-2020)"],
        ["ML Modeling", "scikit-learn (CART, RF, GB)", "DecisionTree, RandomForest, GradientBoosting, SimpleImputer"],
        ["Evaluation", "scikit-learn + onset metric", "Macro-F1, Precision/Recall/F1, and New Flood Onset Recall"],
        ["Visualization", "Matplotlib", "Generating all 6 Colab charts, poster figures, and report plots"],
        ["Event Dataset", "INDOFLOODS (Central India)", "flood_dataset_central_india.csv (873) & metadata_indofloods.csv"],
        ["Daily Cache", "daily_flood_dataset_v2.csv", "41,625-row monsoon weather and next-day flood label table"],
    ],
    col_widths=[1.35, 2.00, 3.10]
)

add_subheading("3.1 Key Technical Choices in the Stack")
add_bullet("Google Colab with Drive Persistence", "To make live demonstration reliable without repeated manual uploads, Group5_flood_risk.ipynb mounts Google Drive automatically and reads the three project CSVs directly from MyDrive/FloodRisk_GRP05/.")
add_bullet("scikit-learn Tree Ensembles", "Tree ensembles handle mixed-scale meteorological variables (millimeters of rain, percentage humidity, degrees Celsius, and one-hot basin flags) without requiring fragile feature scaling.")
add_bullet("Strict Chronological Splitting", "Instead of random shuffling via train_test_split, time-ordered splits ensure models never peek at future storms while training.")

# ------------------------------------------------------------------
# CHAPTER 4: LEARNING ACTIVITIES DURING THE SIP
# ------------------------------------------------------------------
add_chapter_heading("Chapter 4: Learning Activities During the SIP", page_break=True)

add_body(
    "The Skill Internship Program followed a structured 10-day progression mapped directly to the Centre for AI module syllabus "
    "'Predictive Analytics and Modelling using Python'. Each day's guided concepts were applied immediately to clean, model, and validate "
    "the Group 5 Central India flood dataset."
)

add_table_caption("Table 4.1: Day-wise learning activities aligned with the SIP syllabus and Group 5 execution.")
add_styled_table(
    headers=["Day", "Module Topic (Syllabus)", "Hands-On Activity Performed for Group 5"],
    rows=[
        ["Day 1", "Intro to Predictive Analytics", "Defined flood problem, inspected INDOFLOODS schema, mapped CWC thresholds."],
        ["Day 2", "Preprocessing (pandas/NumPy)", "Cleaned Central India events, removed faulty station Yelli and invalid gaps."],
        ["Day 3", "Regression Models", "Studied trend modeling and rainfall-to-peak-stage relations in river records."],
        ["Day 4", "ML with scikit-learn", "Built baseline scikit-learn pipelines with SimpleImputer and fixed random seed."],
        ["Day 5", "Classification Models", "Formulated Part A (4-class) and Part B (5-class vs merged 3-class) setups."],
        ["Day 6", "Decision Tree & Ensembles", "Trained Decision Tree, Random Forest (400 trees), and Gradient Boosting."],
        ["Day 7", "Time-Series Basics", "Fetched NASA POWER (1981-2020), built 1d-15d windows, set temporal splits."],
        ["Day 8", "Model Evaluation Metrics", "Replaced 96% accuracy with Macro-F1, Severe Recall/Prec., and Onset Recall."],
        ["Day 9", "End-to-End ML Pipeline", "Added balanced GB weights, Basin & window ablation, and 6 Colab graphs."],
        ["Day 10", "Evaluation & Exhibition", "Verified full notebook run and prepared A3 poster, 6-slide deck, and report."],
    ],
    col_widths=[0.65, 2.05, 3.75]
)

add_subheading("4.1 Progression from Core Concepts to Project Ownership")
add_body(
    "A key lesson from Days 5 through 8 was moving beyond default settings. Testing models across 41,625 monsoon days exposed how class "
    "imbalance hides missed flood starts, and adding sample weights, Basin flags, and the 1d-15d rainfall window ablation on Day 9 "
    "completed the diagnostic study."
)

# ------------------------------------------------------------------
# CHAPTER 5: PROPOSED HYBRID MODEL AND MATHEMATICAL FORMULATION
# ------------------------------------------------------------------
add_chapter_heading("Chapter 5: Proposed Hybrid Model and Mathematical Formulation", page_break=True)

add_subheading("5.1 Hybrid Architecture Overview")
add_body(
    "Because this project addresses software-based predictive modeling rather than hardware kit fabrication, Chapter 5 details the proposed "
    "hybrid hydro-meteorological architecture and its mathematical basis. The system is hybrid in two respects: first, it merges dynamic daily "
    "atmospheric time-window features from NASA POWER (short rainfall spikes, multi-day cumulative rainfall, temperature, and humidity) with static "
    "spatial and basin descriptors from INDOFLOODS (latitude, longitude, one-hot Basin flags, and catchment properties in Part A). Second, it pairs "
    "parallel variance-reducing bagging (Random Forest with balanced subsample weights) with sequential error-correcting boosting (Gradient Boosting "
    "with inverse-frequency sample weights) across a dual-track design."
)

add_figure(
    "chart_architecture.png",
    "Figure 5.1: Proposed hybrid architecture combining INDOFLOODS, NASA POWER rolling windows, dual Part A/Part B modeling, and onset evaluation.",
    width_in=6.2
)

add_subheading("5.2 Dataset Construction and Preprocessing")
add_body(
    "Experiments rely on two linked datasets. In Part A, flood_dataset_central_india.csv contains 873 flood events across four Central India basins: "
    "Godavari (430), Tapi (338), Narmada (99), and Mahi (6), after excluding faulty station Yelli and gauges with missing or zero warning-to-danger "
    "margins. Events span 405 Severe, 206 Low, 152 Moderate, and 110 High cases. Missing numeric catchment fields are imputed using training-set medians "
    "only, and rows are split chronologically 80/20 by Start Date (698 train, 175 test)."
)
add_body(
    "In Part B, daily weather (1981 to 2020) was downloaded from the NASA POWER Agroclimatology API for seven reliable Central India gauges spanning "
    "three basins: Burhanpur and Yerli (Tapi), Pauni, Jagdalpur, and Bamni (balharsha) (Godavari), and Hoshangabad and Barmanghat (Narmada). "
    "Sentinel values (-999) were converted to NaN, daily records were restricted to each station's valid operating years and the June-to-October "
    "monsoon window, and causal rolling rainfall features plus one-hot Basin columns were built. This produced 41,625 clean daily observations: "
    "39,537 No flood (95.0%), 1,453 Severe, 249 Moderate, 203 Low, and 183 High. A strict chronological 80/20 split places 33,299 days "
    "(1981-06-01 to 2012-06-14) in training and 8,326 days (2012-06-15 to 2019-10-31) in testing, including 73 new flood onset days where today "
    "has no flood and tomorrow floods."
)

add_figure(
    "chart_basin_overview.png",
    "Figure 5.2: Distribution of Central India flood events by river basin and CWC severity class (Part A, n = 873).",
    width_in=6.0
)

add_subheading("5.3 Mathematical Formulation")

add_body("1. Causal Cumulative Rainfall Windows: Given daily NASA POWER precipitation r(t) (PRECTOTCORR in mm/day), cumulative rainfall over a k-day trailing window ending on day t is computed using only past and present days:")
add_equation(
    "R\u2096(t) = \u2211 (j = 0 to k \u2212 1) r(t \u2212 j),     k \u2208 {1, 3, 7, 10, 15}",
    "1",
    "Here k = 1 gives same-day rain (rain_t0), shifted r(t-1) gives previous-day rain (rain_t-1), and k = 3, 7, 15 capture multi-day catchment wetness."
)

add_body("2. Official CWC Severity Partitioning: For a station with Warning Level W, Danger Level D, margin \u0394 = D - W, and observed peak water height H_peak, the flood severity label y(t+1) for day t+1 is defined as:")
add_equation(
    "y = Severe (H_peak > D);   High (W + (2/3)\u0394 \u2264 H_peak \u2264 D)\n"
    "Mod (W + (1/3)\u0394 \u2264 H_peak < W + (2/3)\u0394);   Low (W \u2264 H_peak < W + (1/3)\u0394)",
    "2",
    "Non-flood days receive label 'No flood'. In the 3-class setup, Low, Moderate, and High are merged into a single 'Flood' tier."
)

add_body("3. Decision Tree (CART) Gini Impurity Splitting: At each tree node containing sample subset S with K classes and class proportions p_c, splits maximize impurity reduction \u0394G:")
add_equation(
    "G(S) = 1 \u2212 \u2211 (c = 1..K) p_c\u00b2\n"
    "\u0394G = G(S) \u2212 [ (|S_L|/|S|) G(S_L) + (|S_R|/|S|) G(S_R) ]",
    "3",
    "Single Decision Trees (max_depth = 6 in Part A, 8 in Part B) use balanced class weights so rare flood classes influence split thresholds fairly."
)

add_body("4. Random Forest Ensemble Averaging: Random Forest fits B = 400 randomized trees on bootstrap samples with balanced subsample weights and averages predicted class probabilities:")
add_equation(
    "P_RF(y = c | x) = (1 / B) \u2211 (b = 1..B) p_b(y = c | x)\n"
    "y\u0302_RF = argmax_c P_RF(y = c | x)",
    "4",
    "Combining B = 400 trees with min_samples_leaf = 3 lowers variance substantially compared to a single Decision Tree."
)

add_body("5. Sample-Weighted Gradient Boosting: Because scikit-learn's GradientBoostingClassifier does not expose class_weight, inverse-frequency sample weights w_c are passed during fit while additive log-odds F_m,c(x) update across M = 100 stages:")
add_equation(
    "w_c = N / (K \u00b7 N_c),       F_m,c(x) = F_(m\u22121),c(x) + \u03b7 \u00b7 h_m,c(x)",
    "5",
    "where N is training sample count, N_c is class c count, \u03b7 = 0.1 is the learning rate, and h_m,c(x) fits the weighted negative gradient of multinomial deviance loss."
)
add_equation(
    "P_m(y = c | x) = exp(F_m,c(x)) / \u2211 (j = 1..K) exp(F_m,j(x))",
    "6",
    "The multiclass softmax transform maps boosted log-odds scores F_m,c(x) into calibrated class probabilities."
)

# ------------------------------------------------------------------
# CHAPTER 6: MODEL IMPLEMENTATION, EXPERIMENTS, AND RESULTS
# ------------------------------------------------------------------
add_chapter_heading("Chapter 6: Model Implementation, Experiments, and Results", page_break=True)

add_subheading("6.1 Performance Metrics Used")
add_body(
    "Because 96.0% of the Part B test set (7,994 out of 8,326 days) consists of 'No flood' days, raw accuracy is misleading: a trivial model predicting "
    "'No flood' every day scores 96.0% accuracy while catching zero floods. Evaluation therefore relies on per-class Precision, Recall, F1-score, "
    "unweighted Macro-F1 across all K classes, and New Flood Onset Recall (fraction of brand-new flood transitions flagged before they start):"
)
add_equation(
    "Precision_c = TP_c / (TP_c + FP_c),    Recall_c = TP_c / (TP_c + FN_c)\n"
    "F1_c = 2\u00b7Precision_c\u00b7Recall_c / (Precision_c + Recall_c)",
    "7"
)
add_equation(
    "Macro-F1 = (1 / K) \u2211 (c = 1..K) F1_c\n"
    "Onset Recall = #{t: flood_t=0, flood_(t+1)>0, y\u0302_t\u2260No flood} / #{t: flood_t=0, flood_(t+1)>0}",
    "8",
    "New Flood Onset Recall ensures a model earns credit only when it catches the start of a new flood rather than coasting on already-ongoing floods."
)

add_subheading("6.2 Part A Results: Event Severity Classification")
add_body(
    "Across 873 Central India flood events (698 train, 175 test, 4 classes), Random Forest achieved the top Macro-F1 of 0.323, followed by balanced "
    "Gradient Boosting (0.310), unweighted Gradient Boosting (0.298), and Decision Tree (0.277), outperforming the 0.250 random-chance baseline. "
    "Testing individual pre-flood rainfall windows showed that 1-day (T1d: 0.313 GB, 0.309 RF) and 3-day (T3d: 0.312 RF) carried stronger severity "
    "separation than 7-day (0.241 RF) or 10-day (0.286 RF) alone when non-flood days were excluded."
)

add_figure(
    "chart_part_a_windows.png",
    "Figure 6.1: Part A pre-flood rainfall window comparison across T1d, T3d, T7d, T10d, and combined windows (n = 873).",
    width_in=5.6
)

add_subheading("6.3 Part B Results: Next-Day Forecast, 3-Class Merge, and Basin Impact")
add_body(
    "In the 5-class daily setup, Low (49 test days), Moderate (33), and High (20) are too rare for trees to separate reliably, keeping Macro-F1 "
    "between 0.209 and 0.256. Merging those three intermediate classes into one 'Flood' tier (102 test days) lifted Random Forest Macro-F1 by 90% "
    "(from 0.254 to 0.483) and unweighted Gradient Boosting from 0.256 to 0.483. Including one-hot encoded Basin features further raised Random Forest "
    "3-class Macro-F1 from 0.477 to 0.483 and improved New Onset Recall from 53.4% to 56.2%."
)

add_table_caption("Table 6.1: Part B model comparison across 5-class and 3-class test setups (2012-2019, n = 8,326).")
add_styled_table(
    headers=["Part B Model (3-Class, n=8,326)", "5-Class Macro-F1", "3-Class Macro-F1", "Severe Recall", "Severe Prec.", "New Onset Recall"],
    rows=[
        ["Decision Tree (balanced)", "0.209", "0.366", "40.4%", "7.7%", "93.2%"],
        ["Random Forest (balanced)", "0.254", "0.483", "48.7%", "18.9%", "56.2%"],
        ["Gradient Boosting (unweighted)", "0.256", "0.483", "33.9%", "29.1%", "27.4%"],
        ["Gradient Boosting (balanced)", "0.233", "0.397", "53.9%", "10.7%", "95.9%"],
    ],
    col_widths=[1.85, 0.90, 0.90, 0.85, 0.85, 0.95],
    highlight_row=1
)

add_body(
    "Table 6.1 highlights a major operational trade-off. Although unweighted Gradient Boosting matches Random Forest on 3-class Macro-F1 (0.483), "
    "it detects only 27.4% of new flood starts (missing 53 of 73 onset transitions). Applying balanced sample weights raises Gradient Boosting's "
    "New Flood Onset Recall to 95.9% (70 out of 73) and lifts Severe recall to 53.9%, trading off lower Severe precision (10.7%). Random Forest "
    "maintains the strongest overall balance across Macro-F1 (0.483) and Severe F1 (0.272), correctly identifying 112 of 230 Severe flood days "
    "(Figure 6.3)."
)

add_figure(
    "chart_models.png",
    "Figure 6.2: Part B model comparison showing 5-class vs 3-class Macro-F1 (left) and All-Flood vs New-Onset Recall (right).",
    width_in=6.1
)

add_figure(
    "chart_confusion_3class.png",
    "Figure 6.3: Random Forest 3-class confusion matrix on 8,326 test days (2012-2019), capturing 112 of 230 Severe flood days.",
    width_in=4.3
)

add_subheading("6.4 Rainfall Time-Window Ablation and Feature Drivers")
add_body(
    "Retraining Part B models with one rainfall window at a time alongside fixed weather (T2M, RH2M, month) and spatial inputs (latitude, longitude, Basin) "
    "confirms that multi-day rainfall accumulation steadily improves skill (Table 6.2 and Figure 6.4). Random Forest Macro-F1 rises from 0.454 (1-day) "
    "to 0.455 (3-day), 0.464 (7-day), and 0.468 (15-day), reaching 0.483 when all windows are combined, while Severe recall rises from 35.7% to 48.7%. "
    "Feature importance scores (Figure 6.5) rank relative humidity RH2M (15.1%), 15-day rain (12.2%), 7-day rain (12.1%), and 3-day rain (10.7%) "
    "as the top Random Forest predictors."
)

add_table_caption("Table 6.2: Part B rainfall time-window ablation study (3-class test set, n = 8,326).")
add_styled_table(
    headers=["Rainfall Window Subset", "DT Macro-F1", "RF Macro-F1", "RF Severe Rec.", "Bal. GB Macro-F1", "Bal. GB Onset Rec."],
    rows=[
        ["1-day (rain_t0, rain_t-1)", "0.371", "0.454", "35.7%", "0.379", "93.2%"],
        ["3-day cumulative", "0.356", "0.455", "38.7%", "0.377", "94.5%"],
        ["7-day cumulative", "0.361", "0.464", "45.2%", "0.382", "94.5%"],
        ["15-day cumulative", "0.367", "0.468", "45.2%", "0.375", "90.4%"],
        ["All windows combined", "0.366", "0.483", "48.7%", "0.397", "95.9%"],
    ],
    col_widths=[1.75, 0.85, 0.85, 0.95, 0.95, 0.95],
    highlight_row=4
)

add_figure(
    "chart_windows.png",
    "Figure 6.4: Part B rainfall time-window comparison showing steady gains from multi-day cumulative rainfall.",
    width_in=5.6
)

add_figure(
    "chart_importance.png",
    "Figure 6.5: Feature importance distribution for 3-class Random Forest and Balanced Gradient Boosting.",
    width_in=5.6
)

# ------------------------------------------------------------------
# CHAPTER 7: LEARNING OUTCOMES
# ------------------------------------------------------------------
add_chapter_heading("Chapter 7: Learning Outcomes", page_break=True)

add_body(
    "Completing this end-to-end flood forecasting study under the SIP30028 curriculum produced concrete technical and analytical skills "
    "that extend directly to industry data science workflows:"
)
add_bullet(
    "End-to-End Pipeline Engineering in Python",
    "Built an automated workflow from raw INDOFLOODS CSVs and live NASA POWER API queries through cleaning, feature engineering, "
    "chronological evaluation, and reproducible Google Drive-backed Colab execution."
)
add_bullet(
    "Leak-Free Time-Series Discipline",
    "Learned why random train/test splitting inflates validation numbers on weather sequences and enforced strict causal rolling sums "
    "with a 1981-2012 / 2012-2019 temporal split plus train-only median imputation."
)
add_bullet(
    "Imbalanced Metric & Threshold Literacy",
    "Recognized why 96% accuracy hides total failure on rare floods, and practiced using Macro-F1, Severe Precision/Recall, and custom "
    "New Flood Onset Recall to evaluate early-warning readiness honestly."
)
add_bullet(
    "Understanding Model Behavior Trade-Offs",
    "Observed firsthand how bagging (Random Forest) controls variance for balanced precision-recall (0.483 Macro-F1), whereas sample-weighted "
    "boosting prioritizes high-sensitivity detection (95.9% new-onset recall) at the cost of extra false alarms."
)
add_bullet(
    "Technical Communication & Visual Storytelling",
    "Translated numerical experiments into clear exhibition deliverables, including inline Colab diagnostics, a printable A3 exhibition poster, "
    "a 6-slide presentation, and this structured technical report."
)

# ------------------------------------------------------------------
# CHAPTER 8: CHALLENGES AND PROBLEM SOLVING
# ------------------------------------------------------------------
add_chapter_heading("Chapter 8: Challenges and Problem Solving", page_break=True)

add_body(
    "Real environmental datasets rarely arrive clean or complete. Several practical roadblocks surfaced during implementation, and each required "
    "a targeted engineering fix or documented modeling adjustment:"
)

add_bullet(
    "Missing Daily River Gauge Readings (river_gauge_lag1)",
    "Problem: Yesterday's river water level is one of the strongest predictors of tomorrow's flood, but INDOFLOODS logs only event peak stages "
    "rather than continuous daily gauge time series. Solution: Documented this data boundary openly as the main cause of moderate Severe precision "
    "(18.9% in RF) and compensated using 3-day, 7-day, and 15-day cumulative rainfall plus relative humidity (RH2M) as proxies for catchment saturation."
)
add_bullet(
    "Sparse Intermediate Severity Classes",
    "Problem: In 5-class daily testing, Low (49 rows), Moderate (33 rows), and High (20 rows) lacked enough examples for stable splits, trapping "
    "Macro-F1 around 0.254. Solution: Tested a 3-class formulation merging Low, Moderate, and High into 'Flood' (102 test rows), lifting Random Forest "
    "Macro-F1 to 0.483 while preserving 'Severe' as a dedicated danger tier."
)
add_bullet(
    "Gradient Boosting Ignoring Minority Flood Onsets",
    "Problem: scikit-learn's GradientBoostingClassifier has no built-in class_weight parameter, causing unweighted boosting to catch only 27.4% of "
    "new flood starts. Solution: Computed inverse-frequency weights via compute_sample_weight('balanced', y_train) and passed them into fit(), lifting "
    "New Flood Onset Recall from 27.4% to 95.9%."
)
add_bullet(
    "Faulty Gauges, Sentinel Values, and Zero Margins",
    "Problem: Station Yelli contained corrupted threshold records, some gauges had zero warning-to-danger difference, and NASA POWER used -999 for "
    "missing weather entries. Solution: Filtered out invalid gauges, replaced -999 with NaN, restricted rows to active gauge years and June-October "
    "monsoon months, and applied train-only median imputation."
)
add_bullet(
    "Colab File Re-Upload Friction",
    "Problem: Re-uploading three CSV files (over 5.6 MB combined) before every demonstration slows live execution and risks missing-path errors. "
    "Solution: Added automatic Google Drive mounting in the Colab notebook with a local fallback so all cells run cleanly in one click."
)

# ------------------------------------------------------------------
# CHAPTER 9: CONCLUSION AND FUTURE SCOPE
# ------------------------------------------------------------------
add_chapter_heading("Chapter 9: Conclusion and Future Scope", page_break=True)

add_subheading("9.1 Conclusion")
add_body(
    "This SIP project built and verified a complete Python predictive analytics pipeline for rainfall-based flood risk forecasting across Central India "
    "using INDOFLOODS and NASA POWER daily weather records. Evaluating both event-level severity (Part A: 873 events) and daily next-day prediction "
    "(Part B: 41,625 monsoon rows) yielded three clear takeaways:"
)
add_bullet(
    "Class Design Eliminates Minority Collapse",
    "Merging sparse Low, Moderate, and High tiers into a single Flood class fixes zero-recall failure on intermediate classes and boosts Random Forest "
    "Macro-F1 from 0.254 to 0.483."
)
add_bullet(
    "Sample Weighting Controls Early-Warning Sensitivity",
    "Unweighted Gradient Boosting misses 72.6% of new flood starts despite a 0.483 Macro-F1 score. Inverse-frequency weights raise New Flood Onset Recall "
    "to 95.9% (70 of 73 transitions) for high-sensitivity alerting, while Random Forest offers the best overall precision-recall balance."
)
add_bullet(
    "Multi-Day Cumulative Rainfall Outperforms Single-Day Rain",
    "7-day (0.464) and 15-day (0.468) rainfall totals beat 1-day rain (0.454), and combining short spikes (t0, t-1) with multi-day wetness (3d, 7d, 15d), "
    "RH2M, and Basin produces the strongest forecasts (0.483 Macro-F1, 48.7% Severe recall)."
)

add_subheading("9.2 Future Scope")
add_body(
    "Two dataset constraints cap current Severe precision at 18.9% in Random Forest: missing daily river gauge readings (river_gauge_lag1) in INDOFLOODS "
    "and NASA POWER's coarse 0.5-degree spatial grid, which smooths localized cloudbursts. Future improvements can directly address these gaps:"
)
add_bullet("Integrate Daily CWC River Water Levels", "Adding yesterday's actual river stage and rate of rise alongside cumulative rainfall will sharply cut false alarms.")
add_bullet("Upgrade to High-Resolution IMD Rainfall Grids", "Replacing 0.5-degree satellite estimates with 0.25-degree IMD station-gridded rainfall will better capture intense localized storms.")
add_bullet("Probability Threshold Calibration", "Tuning decision thresholds per river basin and adding upstream-to-downstream gauge lag features can turn this prototype into a practical operational warning tool.")

# ------------------------------------------------------------------
# CHAPTER 10: REFERENCES
# ------------------------------------------------------------------
add_chapter_heading("Chapter 10: References", page_break=True)

refs = [
    "[1] S. K. Kuntla and M. Saharia, 'INDOFLOODS: A Comprehensive Database for Flood Events in India Enhanced with Catchment Attributes,' Bulletin of the American Meteorological Society (BAMS), vol. 106, no. 2, pp. E333-E343, 2025. DOI: 10.1175/BAMS-D-24-0008.1 (Zenodo Dataset: 10.5281/zenodo.14584655).",
    "[2] S. K. Kuntla and M. Saharia, 'Peak Flood Prediction in Indian Rivers Using Interpretable Machine Learning,' IEEE International Geoscience and Remote Sensing Symposium (IGARSS), 2025. DOI: 10.1109/IGARSS55030.2025.11242832.",
    "[3] NASA Langley Research Center (LaRC), 'POWER Project Data Sets (Prediction Of Worldwide Energy Resources) Agroclimatology Daily API: PRECTOTCORR, T2M, RH2M,' 1981-2020. Available: https://power.larc.nasa.gov/",
    "[4] M. A. Tehrany, B. Pradhan, and M. N. Jebur, 'Flood susceptibility assessment using GIS-based support vector machine model with different kernel types,' Catena, vol. 125, pp. 91-101, 2015. DOI: 10.1016/j.catena.2014.10.017.",
    "[5] A. Mosavi, P. Ozturk, and K.-W. Chau, 'Flood Prediction Using Machine Learning Models: Literature Review,' Water, vol. 10, no. 11, art. 1536, 2018. DOI: 10.3390/w10111536.",
    "[6] F. Kratzert, D. Klotz, C. Brenner, K. Schulz, and M. Herrnegger, 'Rainfall-runoff modelling using Long Short-Term Memory (LSTM) networks,' Hydrology and Earth System Sciences, vol. 22, pp. 6005-6022, 2018. DOI: 10.5194/hess-22-6005-2018.",
    "[7] S. Sankaranarayanan, M. Prabhakar, S. Satish, P. Jain, A. Ramprasad, and A. Krishnan, 'Flood prediction based on weather parameters using deep learning,' Journal of Water and Climate Change, vol. 11, no. 4, pp. 1766-1783, 2020. DOI: 10.2166/wcc.2019.321.",
    "[8] W. Chen, Y. Li, W. Xue, H. Shahabi, S. Li, H. Hong, X. Wang, H. Bian, S. Zhang, H. Xu, and B. B. Ahmad, 'Modeling flood susceptibility using data-driven approaches of naive Bayes tree, alternating decision tree, and random forest methods,' Science of The Total Environment, vol. 701, art. 134979, 2020. DOI: 10.1016/j.scitotenv.2019.134979.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.2
    r = p.add_run(ref)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.font.color.rgb = INK

# ------------------------------------------------------------------
# 3. Update Table 1 (Contents Table) with all 10 chapters
# ------------------------------------------------------------------
toc_tbl = doc.tables[1]
toc_entries = [
    ("1", "Introduction", TOC_PAGE_NUMS[0]),
    ("2", "Objectives of the SIP", TOC_PAGE_NUMS[1]),
    ("3", "Tools, Software, and Technologies Used", TOC_PAGE_NUMS[2]),
    ("4", "Learning Activities During the SIP", TOC_PAGE_NUMS[3]),
    ("5", "Proposed Hybrid Model and Mathematical Formulation", TOC_PAGE_NUMS[4]),
    ("6", "Model Implementation, Experiments, and Results", TOC_PAGE_NUMS[5]),
    ("7", "Learning Outcomes", TOC_PAGE_NUMS[6]),
    ("8", "Challenges and Problem Solving", TOC_PAGE_NUMS[7]),
    ("9", "Conclusion and Future Scope", TOC_PAGE_NUMS[8]),
    ("10", "References", TOC_PAGE_NUMS[9]),
]

for i, (sr, title, pg) in enumerate(toc_entries):
    row = toc_tbl.rows[i + 1]
    for c_i, val in enumerate([sr, title, pg]):
        cell = row.cells[c_i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)

doc.save(OUT_DOCX)
print("Saved DOCX:", OUT_DOCX)
