import os

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DOCX = os.path.join(BASE_DIR, 'Ayushi_Agrawal_Flood_Risk_Research_Paper.docx')

NAVY_HEX = '1B365D'
INK_HEX = '111827'
MUTED_HEX = '4B5563'
RULE_HEX = 'CBD5E1'
LIGHT_RULE_HEX = 'E2E8F0'
TINT_HEX = 'F8FAFC'
HDR_FILL_HEX = 'F1F5F9'
WIN_FILL_HEX = 'EFF6FF'

NAVY = RGBColor(0x1B, 0x36, 0x5D)
H2_SLATE = RGBColor(0x1E, 0x29, 0x3B)
INK = RGBColor(0x11, 0x18, 0x27)
CAPTION_DARK = RGBColor(0x37, 0x41, 0x51)
MUTED = RGBColor(0x4B, 0x55, 0x63)
HF_GRAY = RGBColor(0x6B, 0x72, 0x80)

CONTENT_WIDTH_IN = 6.90

doc = docx.Document()

# ------------------------------------------------------------------
# Page setup: top/bottom 0.75 in, left/right 0.80 in, hf 0.40 in
# ------------------------------------------------------------------
sec = doc.sections[0]
sec.top_margin = Inches(0.75)
sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.80)
sec.right_margin = Inches(0.80)
sec.header_distance = Inches(0.40)
sec.footer_distance = Inches(0.40)

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(10.5)
normal.font.color.rgb = INK


# ------------------------------------------------------------------
# XML helpers
# ------------------------------------------------------------------
def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=65, bottom=65, left=95, right=95):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge, spec in [('top', top), ('left', left), ('bottom', bottom), ('right', right)]:
        if spec is None:
            continue
        el = OxmlElement(f'w:{edge}')
        val, sz, color = spec
        el.set(qn('w:val'), val)
        if sz is not None:
            el.set(qn('w:sz'), str(sz))
        if color is not None:
            el.set(qn('w:color'), color)
        el.set(qn('w:space'), '0')
        tcBorders.append(el)
    tcPr.append(tcBorders)


def clear_table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(tblBorders)


def set_paragraph_border(paragraph, edge='bottom', sz=6, color=RULE_HEX, space=6):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    el = OxmlElement(f'w:{edge}')
    el.set(qn('w:val'), 'single')
    el.set(qn('w:sz'), str(sz))
    el.set(qn('w:space'), str(space))
    el.set(qn('w:color'), color)
    pBdr.append(el)
    pPr.append(pBdr)


def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))


def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))


def set_table_fixed_width(tbl, col_widths):
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblW = OxmlElement('w:tblW')
    tblW.set(qn('w:w'), str(int(round(sum(col_widths) * 1440))))
    tblW.set(qn('w:type'), 'dxa')
    tblPr.append(tblW)
    tblLayout = OxmlElement('w:tblLayout')
    tblLayout.set(qn('w:type'), 'fixed')
    tblPr.append(tblLayout)


def add_run_styled(p, text, size=10.5, bold=False, italic=False, color=INK, sub=False, sup=False):
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    if sub:
        r.font.subscript = True
    if sup:
        r.font.superscript = True
    return r


# ------------------------------------------------------------------
# Typography builders
# ------------------------------------------------------------------
def add_section_heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    add_run_styled(p, text, size=12.5, bold=True, color=NAVY)
    return p


def add_subheading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    add_run_styled(p, text, size=11, bold=True, color=H2_SLATE)
    return p


def add_body(text, space_after=5, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = keep_with_next
    add_run_styled(p, text, size=10.5, color=INK)
    return p


def add_bullet(lead, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    add_run_styled(p, '• ', size=10.5, bold=True, color=NAVY)
    if lead:
        add_run_styled(p, lead + ': ', size=10.5, bold=True, color=INK)
    add_run_styled(p, text, size=10.5, color=INK)
    return p


def add_equation_block(lines_tokens, eq_num, desc=None):
    """Render an equation in a borderless 2-column table with centered math and right-aligned (N)."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths = [6.25, 0.65]
    set_table_fixed_width(tbl, col_widths)
    clear_table_borders(tbl)
    set_row_cant_split(tbl.rows[0])

    c_math = tbl.cell(0, 0)
    c_num = tbl.cell(0, 1)
    c_math.width = Inches(col_widths[0])
    c_num.width = Inches(col_widths[1])
    set_cell_margins(c_math, top=40, bottom=40, left=40, right=40)
    set_cell_margins(c_num, top=40, bottom=40, left=20, right=20)
    c_math.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for idx, tokens in enumerate(lines_tokens):
        p = c_math.paragraphs[0] if idx == 0 else c_math.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2 if idx < len(lines_tokens) - 1 else 0)
        p.paragraph_format.line_spacing = 1.15
        if desc is not None:
            p.paragraph_format.keep_with_next = True
        for tok in tokens:
            text, style = tok[0], tok[1] if len(tok) > 1 else ''
            add_run_styled(
                p,
                text,
                size=10.5,
                bold=('b' in style),
                italic=('i' in style),
                color=INK,
                sub=('_' in style),
                sup=('^' in style),
            )

    pn = c_num.paragraphs[0]
    pn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pn.paragraph_format.space_before = Pt(0)
    pn.paragraph_format.space_after = Pt(0)
    if desc is not None:
        pn.paragraph_format.keep_with_next = True
    add_run_styled(pn, f'({eq_num})', size=10, color=CAPTION_DARK)

    if desc:
        dp = doc.add_paragraph()
        dp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        dp.paragraph_format.space_before = Pt(2)
        dp.paragraph_format.space_after = Pt(5)
        dp.paragraph_format.line_spacing = 1.12
        add_run_styled(dp, desc, size=9.5, italic=True, color=MUTED)


def add_table_caption(label, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    add_run_styled(p, label + ': ', size=9.5, bold=True, color=NAVY)
    add_run_styled(p, title, size=9.5, italic=True, color=CAPTION_DARK)


def add_booktabs_table(headers, rows, col_widths, highlight_row=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_width(tbl, col_widths)
    clear_table_borders(tbl)

    set_row_header(tbl.rows[0])
    for row in tbl.rows:
        set_row_cant_split(row)

    top_rule = ('single', 12, NAVY_HEX)
    hdr_rule = ('single', 6, NAVY_HEX)
    row_rule = ('single', 4, LIGHT_RULE_HEX)
    bot_rule = ('single', 12, NAVY_HEX)

    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.width = Inches(col_widths[c_i])
        set_cell_shading(cell, HDR_FILL_HEX)
        set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
        set_cell_borders(cell, top=top_rule, bottom=hdr_rule, left=('none', 0, 'auto'), right=('none', 0, 'auto'))
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_i == 0 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        add_run_styled(p, h, size=9, bold=True, color=NAVY)

    n_rows = len(rows)
    for r_i, row in enumerate(rows):
        is_last = (r_i == n_rows - 1)
        is_win = (highlight_row is not None and r_i == highlight_row)
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i + 1, c_i)
            cell.width = Inches(col_widths[c_i])
            if is_win:
                set_cell_shading(cell, WIN_FILL_HEX)
            elif r_i % 2 == 1:
                set_cell_shading(cell, TINT_HEX)
            set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
            set_cell_borders(
                cell,
                bottom=bot_rule if is_last else row_rule,
                left=('none', 0, 'auto'),
                right=('none', 0, 'auto'),
            )
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            add_run_styled(p, str(val), size=9, bold=is_win, color=INK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = Pt(1)
    add_run_styled(sp, '', size=1)


def add_figure(img_name, fig_label, caption_text, width_in=5.8):
    img_path = os.path.join(BASE_DIR, img_name)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run()
    r.add_picture(img_path, width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(3)
    cp.paragraph_format.space_after = Pt(8)
    cp.paragraph_format.line_spacing = 1.12
    add_run_styled(cp, fig_label + ': ', size=9.5, bold=True, color=NAVY)
    add_run_styled(cp, caption_text, size=9.5, italic=True, color=CAPTION_DARK)


def add_page_number_field(paragraph, size=8.5, color=HF_GRAY):
    run = paragraph.add_run()
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.color.rgb = color
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def setup_running_header_footer():
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    # Page 1: NO header; centered page number 1 in footer
    first_hdr = section.first_page_header
    first_hdr.is_linked_to_previous = False
    first_ftr = section.first_page_footer
    first_ftr.is_linked_to_previous = False
    ffp = first_ftr.paragraphs[0]
    ffp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ffp.paragraph_format.space_before = Pt(0)
    ffp.paragraph_format.space_after = Pt(0)
    add_page_number_field(ffp, size=8.5, color=HF_GRAY)

    # Pages 2+: ONLY paper title in italic gray with bottom rule (NO author name)
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    add_run_styled(hp, 'Rainfall-Based Next-Day Flood Risk Prediction', size=8.5, italic=True, color=HF_GRAY)
    set_paragraph_border(hp, edge='bottom', sz=4, color=RULE_HEX, space=4)

    # Pages 2+: centered PAGE field with subtle top rule
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    set_paragraph_border(fp, edge='top', sz=4, color=LIGHT_RULE_HEX, space=4)
    add_page_number_field(fp, size=8.5, color=HF_GRAY)


setup_running_header_footer()

# ------------------------------------------------------------------
# Page 1 Title Block (Author ONLY on Page 1; no Independent Research)
# ------------------------------------------------------------------
title = (
    'Rainfall-Based Next-Day Flood Risk Prediction Across Central India '
    'Using Multi-Day Cumulative Windows and Balanced Tree Ensembles'
)
pt = doc.add_paragraph()
pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
pt.paragraph_format.space_before = Pt(0)
pt.paragraph_format.space_after = Pt(6)
pt.paragraph_format.line_spacing = 1.15
add_run_styled(pt, title, size=16, bold=True, color=NAVY)

pa = doc.add_paragraph()
pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
pa.paragraph_format.space_before = Pt(0)
pa.paragraph_format.space_after = Pt(2)
add_run_styled(pa, 'Ayushi Agrawal', size=11, bold=True, color=INK)

pd = doc.add_paragraph()
pd.alignment = WD_ALIGN_PARAGRAPH.CENTER
pd.paragraph_format.space_before = Pt(0)
pd.paragraph_format.space_after = Pt(10)
add_run_styled(pd, 'December 2026', size=10, color=MUTED)
set_paragraph_border(pd, edge='bottom', sz=6, color=RULE_HEX, space=6)

# ------------------------------------------------------------------
# Abstract & Keywords Callout Box
# ------------------------------------------------------------------
abs_tbl = doc.add_table(rows=1, cols=1)
abs_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_fixed_width(abs_tbl, [CONTENT_WIDTH_IN])
clear_table_borders(abs_tbl)
set_row_cant_split(abs_tbl.rows[0])

acell = abs_tbl.cell(0, 0)
acell.width = Inches(CONTENT_WIDTH_IN)
set_cell_shading(acell, TINT_HEX)
set_cell_margins(acell, top=100, bottom=100, left=160, right=140)
set_cell_borders(
    acell,
    top=('none', 0, 'auto'),
    bottom=('none', 0, 'auto'),
    right=('none', 0, 'auto'),
    left=('single', 18, NAVY_HEX),
)

ah = acell.paragraphs[0]
ah.paragraph_format.space_before = Pt(0)
ah.paragraph_format.space_after = Pt(3)
add_run_styled(ah, 'Abstract', size=10.5, bold=True, color=NAVY)

abstract_text = (
    'Seasonal river flooding during the Indian southwest monsoon (June to October) '
    'causes recurring loss of property, standing crops, and rural road connectivity '
    'across Central India, particularly in the Godavari, Tapi, and Narmada basins. '
    'This paper develops and evaluates a Python-based predictive analytics pipeline '
    'that pairs INDOFLOODS event logs (873 Central India flood events with catchment '
    'metadata) with 39 years of daily satellite-derived weather from the NASA POWER '
    'Agroclimatology API (41,625 monsoon day observations across 7 gauges from 1981 '
    'to 2019). Every feature vector uses strictly causal weather up to day t, including '
    'same-day and previous-day rainfall, multi-day cumulative rainfall windows (3, 7, and '
    '15 days), temperature, relative humidity, coordinates, and one-hot river basin '
    'indicators, to predict flood risk on day t+1. Sparse intermediate severity classes '
    'are tested separately (5-class) and merged (3-class: No flood, Flood, Severe). '
    'Inverse-frequency balancing and a strict chronological 80/20 split are used to '
    'measure real skill. Results show that the 3-class merge lifts Random Forest '
    'Macro-F1 from 0.254 to 0.483, and sample-weighted Gradient Boosting catches 95.9% '
    'of 73 new flood onsets. The main data limitation is the absence of daily river '
    'gauge water levels in INDOFLOODS, which caps Severe precision at 18.9% for '
    'Random Forest.'
)
ab = acell.add_paragraph()
ab.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
ab.paragraph_format.space_before = Pt(0)
ab.paragraph_format.space_after = Pt(5)
ab.paragraph_format.line_spacing = 1.15
add_run_styled(ab, abstract_text, size=9.5, color=INK)

ak = acell.add_paragraph()
ak.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
ak.paragraph_format.space_before = Pt(0)
ak.paragraph_format.space_after = Pt(0)
ak.paragraph_format.line_spacing = 1.15
add_run_styled(ak, 'Keywords: ', size=9, bold=True, color=NAVY)
add_run_styled(
    ak,
    'flood forecasting; INDOFLOODS; NASA POWER; multi-day cumulative rainfall; '
    'class imbalance; Random Forest; Gradient Boosting; new flood onset',
    size=9,
    italic=True,
    color=CAPTION_DARK,
)

# Spacer after Abstract box before 1. Introduction
sp_abs = doc.add_paragraph()
sp_abs.paragraph_format.space_before = Pt(0)
sp_abs.paragraph_format.space_after = Pt(10)
sp_abs.paragraph_format.line_spacing = Pt(1)
add_run_styled(sp_abs, '', size=1)

# ------------------------------------------------------------------
# 1. Introduction
# ------------------------------------------------------------------
add_section_heading('1. Introduction')

add_subheading('1.1 Overview and Problem Context')
add_body('Seasonal river flooding during the Indian southwest monsoon (June to October) causes recurring loss of property, standing crops, and rural road connectivity across Central India, particularly in the Godavari, Tapi, and Narmada basins. Early in the monsoon season, dry soil absorbs moderate rain without overflowing river banks. After several wet days saturate the catchment, however, even an average storm can push river heights past Central Water Commission (CWC) warning and danger marks within 24 hours. Many gauging stations maintain logs of past flood dates and peak heights, yet they lack continuous daily water-level sensors wired into automated alert systems. Forecasting flood risk using only historical rainfall, surface weather, and river basin location is therefore both urgent and practically valuable.')
add_body('The analysis uses two real datasets: INDOFLOODS (873 Central India flood events with catchment metadata) and NASA POWER Agroclimatology daily weather records (merged into 41,625 monsoon day observations across 7 gauges from 1981 to 2019). Even a 24-hour advance alert gives district teams and riverside residents time to clear low-lying bridges, shift livestock, and prepare shelters.')

add_subheading('1.2 Disadvantages of Existing Approaches')
add_body('Conventional flood prediction methods face three clear limitations when applied to regional Indian basins:')
add_bullet('Heavy data requirements of physical hydraulic models', 'Physics-based river routing models need detailed channel cross-sections, upstream dam release schedules, and hourly discharge readings. Publicly curated databases record flood event peaks and catchment descriptors rather than continuous daily water heights, which prevents full hydraulic simulation at many stations.')
add_bullet('Blindness of single-day rainfall rules', 'Threshold alerts that inspect only today\'s rainfall miss soil saturation built up over previous days. A 50 mm storm on dry June soil seldom triggers danger levels, while the same 50 mm following ten rainy days in August can submerge nearby plains.')
add_bullet('The accuracy trap in imbalanced classifiers', 'Across monsoon months, roughly 95% of days are non-flood days. Standard classifiers trained without class balancing reach 94% to 96% accuracy simply by predicting "No flood" almost every day, missing most new flood starts when they begin.')

add_subheading('1.3 Related Literature and Background')
add_body('Over the past decade, flood modeling has moved from static terrain maps toward dynamic weather-driven machine learning. In 2015, Tehrany and colleagues applied GIS-based support vector machines with multiple kernels to map flood-prone zones from slope and land cover, producing useful spatial risk maps that nonetheless stay fixed over time and cannot issue day-by-day warnings. Reviewing broader machine learning flood literature in Water, Mosavi et al. (2018) noted that single decision trees are easy to read but unstable on noisy storm data, recommending ensemble and hybrid learners instead. In the same year, Kratzert et al. (2018) showed that long short-term memory (LSTM) networks capture multi-day runoff memory from weather sequences, though LSTMs require continuous daily discharge records that event-only archives lack.')
add_body('Later work examined Indian weather inputs and tree ensembles directly. Sankaranarayanan et al. (2020) trained deep neural networks on temperature and rainfall indicators for Indian flood prediction, while Chen et al. (2020) showed that random forest handles non-linear environmental interactions more reliably than single trees. Most recently, Kuntla and Saharia (2025) released a standardized database with warning and danger thresholds and catchment attributes across India. Still, converting event-only flood logs into a next-day daily forecast with NASA POWER weather and testing how multi-day rainfall windows (1d, 3d, 7d, 15d) plus balanced weights affect new flood onset detection remained open.')

studies_rows = [
    ['2015', 'Tehrany et al. (GIS + Kernel SVM)', 'Mapped flood-prone terrain using spatial factors', 'Static susceptibility map; no daily forecast'],
    ['2018', 'Mosavi et al. (ML Review, Water)', 'Compared DT, ANN, and ensemble flood models', 'Single trees show high variance; favors hybrids'],
    ['2018', 'Kratzert et al. (LSTM Runoff, HESS)', 'Learned multi-day storage via sequence memory', 'Needs continuous daily discharge records'],
    ['2020', 'Sankaranarayanan et al. (DNN, India)', 'Classified Indian floods from weather features', 'Low interpretability; sensitive to class imbalance'],
    ['2020', 'Chen et al. (Tree Ensembles, STOTEN)', 'Demonstrated random forest stability over single trees', 'Focused on spatial mapping without window ablation'],
    ['2025', 'Kuntla and Saharia (INDOFLOODS)', 'Standardized Indian flood events and catchment traits', 'Event peaks only; no daily next-day window study'],
]
add_table_caption('Table 1', 'Summary of key flood prediction studies and remaining gaps.')
add_booktabs_table(
    headers=['Year', 'Study & Method', 'Key Contribution', 'Remaining Limitation'],
    rows=studies_rows,
    col_widths=[0.55, 2.05, 2.15, 2.15],
)

add_subheading('1.4 Summary of Contributions')
add_body('This paper makes the following contributions:')
add_bullet('Dual-track pipeline', 'Evaluates event-level severity classification on 873 INDOFLOODS events and daily next-day forecasting on 41,625 NASA POWER rows.')
add_bullet('Strict causal feature engineering', 'Uses same-day and previous-day rainfall plus 3-day, 7-day, and 15-day cumulative rainfall windows, temperature, relative humidity, coordinates, and one-hot river basin indicators.')
add_bullet('Severity merging', 'Merges sparse intermediate tiers into a single Flood class, lifting random forest Macro-F1 from 0.254 to 0.483.')
add_bullet('Balanced boosting', 'Uses inverse-frequency sample weights for gradient boosting, raising new flood onset recall to 95.9% (70 of 73 transitions).')

# ------------------------------------------------------------------
# 2. Datasets and Causal Feature Engineering
# ------------------------------------------------------------------
add_section_heading('2. Datasets and Causal Feature Engineering')

add_subheading('2.1 Data Sources and Preprocessing')
add_body('The event dataset INDOFLOODS contains 873 flood events across four Central India basins: Godavari (430), Tapi (338), Narmada (99), and Mahi (6), after excluding faulty station Yelli and gauges with missing or zero warning-to-danger margins. Events span 405 Severe, 206 Low, 152 Moderate, and 110 High cases. Missing numeric catchment fields are imputed using training-set medians only, and rows are split chronologically 80/20 by Start Date (698 train, 175 test).')
add_body('Daily weather (1981 to 2020) was downloaded from the NASA POWER Agroclimatology API for seven reliable Central India gauges spanning three basins: Burhanpur and Yerli (Tapi), Pauni, Jagdalpur, and Bamni (balharsha) (Godavari), and Hoshangabad and Barmanghat (Narmada). Sentinel values (-999) were converted to NaN, daily records were restricted to each station\'s valid operating years and the June-to-October monsoon window, and causal rolling rainfall features plus one-hot Basin columns were built. This produced 41,625 clean daily observations: 39,537 No flood (95.0%), 1,453 Severe, 249 Moderate, 203 Low, and 183 High. A strict chronological 80/20 split places 33,299 days (1981-06-01 to 2012-06-14) in training and 8,326 days (2012-06-15 to 2019-10-31) in testing, including 73 new flood onset days where today has no flood and tomorrow floods.')

add_figure('chart_basin_overview.png', 'Figure 1', 'Distribution of Central India flood events by river basin and CWC severity class (Part A, n = 873).', width_in=5.9)

add_subheading('2.2 Feature Summary')
add_body('Every feature vector uses strictly causal information: a given day uses only rainfall, weather, and calendar data up to and including that day.')
add_bullet('Same-day and previous-day rainfall', 'rain_t0 and rain_t-1 capture day-specific and lagged precipitation.')
add_bullet('Multi-day cumulative rainfall', 'rain_cum_3d, rain_cum_7d, and rain_cum_15d capture catchment wetness over 3, 7, and 15 days.')
add_bullet('Surface weather', 'T2M (mean temperature) and RH2M (relative humidity) describe atmospheric conditions.')
add_bullet('Calendar and geography', 'month, latitude, longitude, and one-hot river basin indicators locate each day in space and time.')

add_subheading('2.3 Chronological Splitting')
add_body('The chronological split prevents the models from peeking at future storms during training. The Part A split is by event Start Date (698 of 873 events in training, 175 in test), and the Part B split is by day (33,299 of 41,625 days in training, 8,326 in test).')

# ------------------------------------------------------------------
# 3. Proposed Hybrid Methodology
# ------------------------------------------------------------------
add_section_heading('3. Proposed Hybrid Methodology')

add_subheading('3.1 Architecture Overview')
add_body('The system is hybrid in two respects: first, it merges dynamic daily atmospheric time-window features from NASA POWER (short rainfall spikes, multi-day cumulative rainfall, temperature, and humidity) with static spatial and basin descriptors from INDOFLOODS (latitude, longitude, one-hot Basin flags, and catchment properties in Part A). Second, it pairs parallel variance-reducing bagging (Random Forest with balanced subsample weights) with sequential error-correcting boosting (Gradient Boosting with inverse-frequency sample weights) across a dual-track design.')
add_figure('chart_architecture.png', 'Figure 2', 'Proposed hybrid architecture combining INDOFLOODS, NASA POWER rolling windows, dual Part A/Part B modeling, and onset evaluation.', width_in=6.1)

add_subheading('3.2 Mathematical Formulation')
add_body('The pipeline is formalized as follows:')

add_body('1. Causal Cumulative Rainfall Windows: Given daily NASA POWER precipitation r(t) (PRECTOTCORR in mm/day), cumulative rainfall over a k-day trailing window ending on day t is computed using only past and present days:', keep_with_next=True)
add_equation_block(
    [[
        ('R', 'i'), ('k', 'i_'), ('(', ''), ('t', 'i'), (') = ∑', ''),
        ('j=0', 'i_'), ('k−1', 'i^'), (' ', ''), ('r', 'i'), ('(', ''),
        ('t', 'i'), (' − ', ''), ('j', 'i'), ('),   ', ''), ('k', 'i'),
        (' ∈ {1, 3, 7, 10, 15}', ''),
    ]],
    '1',
    'Here k = 1 gives same-day rain (rain_t0), shifted r(t − 1) gives previous-day rain (rain_t-1), and k = 3, 7, 15 capture multi-day catchment wetness.',
)

add_body('2. Official CWC Severity Partitioning: For a station with Warning Level W, Danger Level D, margin Δ = D − W, and observed peak water height H_peak, the flood severity label y(t + 1) for day t + 1 is defined as:', keep_with_next=True)
add_equation_block(
    [
        [
            ('y', 'i'), (' = Severe (', ''), ('H', 'i'), ('peak', '_'), (' > ', ''),
            ('D', 'i'), (');   High (', ''), ('W', 'i'), (' + (2/3)Δ ≤ ', ''),
            ('H', 'i'), ('peak', '_'), (' ≤ ', ''), ('D', 'i'), (')', ''),
        ],
        [
            ('Mod (', ''), ('W', 'i'), (' + (1/3)Δ ≤ ', ''), ('H', 'i'), ('peak', '_'),
            (' < ', ''), ('W', 'i'), (' + (2/3)Δ);   Low (', ''), ('W', 'i'),
            (' ≤ ', ''), ('H', 'i'), ('peak', '_'), (' < ', ''), ('W', 'i'),
            (' + (1/3)Δ)', ''),
        ],
    ],
    '2',
    'Non-flood days receive label "No flood". In the 3-class setup, Low, Moderate, and High are merged into a single Flood tier.',
)

add_body('3. Decision Tree (CART) Gini Impurity Splitting: At each tree node containing sample subset S with K classes and class proportions p_c, splits maximize impurity reduction ΔG:', keep_with_next=True)
add_equation_block(
    [
        [
            ('G', 'i'), ('(', ''), ('S', 'i'), (') = 1 − ∑', ''),
            ('c=1', 'i_'), ('K', 'i^'), (' ', ''), ('p', 'i'), ('c', 'i_'), ('2', '^'),
        ],
        [
            ('Δ', ''), ('G', 'i'), (' = ', ''), ('G', 'i'), ('(', ''), ('S', 'i'),
            (') − [ (|', ''), ('S', 'i'), ('L', 'i_'), ('| / |', ''), ('S', 'i'),
            ('|) ', ''), ('G', 'i'), ('(', ''), ('S', 'i'), ('L', 'i_'),
            (') + (|', ''), ('S', 'i'), ('R', 'i_'), ('| / |', ''), ('S', 'i'),
            ('|) ', ''), ('G', 'i'), ('(', ''), ('S', 'i'), ('R', 'i_'), (') ]', ''),
        ],
    ],
    '3',
    'Single decision trees (max_depth = 6 in Part A, 8 in Part B) use balanced class weights so rare flood classes influence split thresholds fairly.',
)

add_body('4. Random Forest Ensemble Averaging: Random Forest fits B = 400 randomized trees on bootstrap samples with balanced subsample weights and averages predicted class probabilities:', keep_with_next=True)
add_equation_block(
    [
        [
            ('P', 'i'), ('RF', '_'), ('(', ''), ('y', 'i'), (' = ', ''), ('c', 'i'),
            (' | ', ''), ('x', 'i'), (') = (1 / ', ''), ('B', 'i'), (') ∑', ''),
            ('b=1', 'i_'), ('B', 'i^'), (' ', ''), ('p', 'i'), ('b', 'i_'),
            ('(', ''), ('y', 'i'), (' = ', ''), ('c', 'i'), (' | ', ''), ('x', 'i'), (')', ''),
        ],
        [
            ('ŷ', 'i'), ('RF', '_'), (' = argmax', ''), ('c', 'i_'), (' ', ''),
            ('P', 'i'), ('RF', '_'), ('(', ''), ('y', 'i'), (' = ', ''), ('c', 'i'),
            (' | ', ''), ('x', 'i'), (')', ''),
        ],
    ],
    '4',
    'Combining B = 400 trees with min_samples_leaf = 3 lowers variance substantially compared to a single decision tree.',
)

add_body('5. Sample-Weighted Gradient Boosting: Because scikit-learn\'s GradientBoostingClassifier does not expose class_weight, inverse-frequency sample weights w_c are passed during fit while additive log-odds F_{m,c}(x) update across M = 100 stages:', keep_with_next=True)
add_equation_block(
    [
        [
            ('w', 'i'), ('c', 'i_'), (' = ', ''), ('N', 'i'), (' / (', ''),
            ('K', 'i'), (' · ', ''), ('N', 'i'), ('c', 'i_'), (')', ''),
        ],
        [
            ('F', 'i'), ('m,c', 'i_'), ('(', ''), ('x', 'i'), (') = ', ''),
            ('F', 'i'), ('m−1,c', 'i_'), ('(', ''), ('x', 'i'), (') + γ · ', ''),
            ('h', 'i'), ('m,c', 'i_'), ('(', ''), ('x', 'i'), (')', ''),
        ],
    ],
    '5',
    'where N is training sample count, N_c is class c count, γ = 0.1 is the learning rate, and h_{m,c}(x) fits the weighted negative gradient of multinomial deviance loss.',
)

add_equation_block(
    [[
        ('P', 'i'), ('m', 'i_'), ('(', ''), ('y', 'i'), (' = ', ''), ('c', 'i'),
        (' | ', ''), ('x', 'i'), (') = exp(', ''), ('F', 'i'), ('m,c', 'i_'),
        ('(', ''), ('x', 'i'), (')) / ∑', ''), ('j=1', 'i_'), ('K', 'i^'),
        (' exp(', ''), ('F', 'i'), ('m,j', 'i_'), ('(', ''), ('x', 'i'), ('))', ''),
    ]],
    '6',
    'The multiclass softmax transform maps boosted log-odds scores F_{m,c}(x) into calibrated class probabilities.',
)

software_rows = [
    ['Language and runtime', 'Python 3 with pandas, NumPy, and scikit-learn', 'Data ingestion, feature engineering, model training, and evaluation.'],
    ['Weather data', 'NASA POWER API (PRECTOTCORR, T2M, RH2M)', 'Daily atmospheric inputs for the 7 gauges.'],
    ['Modeling', 'scikit-learn (Decision Tree, Random Forest, Gradient Boosting)', 'Tree ensembles and boosting for both tracks.'],
    ['Evaluation', 'scikit-learn metrics plus custom new flood onset recall', 'Macro-F1, Precision/Recall/F1, and onset detection.'],
    ['Visualization', 'Matplotlib', 'Reproducing the figures in this paper.'],
    ['Datasets', 'INDOFLOODS and the daily weather table', 'The two input datasets.'],
]
add_table_caption('Table 2', 'Software and experimental setup.')
add_booktabs_table(
    headers=['Category', 'Tool / Resource', 'Specific Role in the Project'],
    rows=software_rows,
    col_widths=[1.45, 2.25, 3.20],
)

# ------------------------------------------------------------------
# 4. Experimental Results and Ablation Analysis
# ------------------------------------------------------------------
add_section_heading('4. Experimental Results and Ablation Analysis')

add_subheading('Evaluation Metrics')
add_body('Because 96.0% of the Part B test set (7,994 out of 8,326 days) consists of "No flood" days, raw accuracy is misleading: a trivial model predicting "No flood" every day scores 96.0% accuracy while catching zero floods. Evaluation therefore relies on per-class Precision, Recall, F1-score, unweighted Macro-F1 across all classes, and New Flood Onset Recall (fraction of brand-new flood transitions flagged before they start).', keep_with_next=True)

add_equation_block(
    [
        [
            ('Precision', ''), ('c', 'i_'), (' = ', ''), ('TP', ''), ('c', 'i_'),
            (' / (', ''), ('TP', ''), ('c', 'i_'), (' + ', ''), ('FP', ''), ('c', 'i_'),
            ('),   Recall', ''), ('c', 'i_'), (' = ', ''), ('TP', ''), ('c', 'i_'),
            (' / (', ''), ('TP', ''), ('c', 'i_'), (' + ', ''), ('FN', ''), ('c', 'i_'), (')', ''),
        ],
        [
            ('F1', ''), ('c', 'i_'), (' = 2 · Precision', ''), ('c', 'i_'),
            (' · Recall', ''), ('c', 'i_'), (' / (Precision', ''), ('c', 'i_'),
            (' + Recall', ''), ('c', 'i_'), (')', ''),
        ],
    ],
    '7',
    'Per-class precision, recall, and F1 measure each class separately.',
)

add_equation_block(
    [
        [
            ('Macro-F1 = (1 / ', ''), ('K', 'i'), (') ∑', ''),
            ('c=1', 'i_'), ('K', 'i^'), (' F1', ''), ('c', 'i_'),
        ],
        [
            ('Onset Recall = #{', ''), ('t', 'i'), (' : flood', ''), ('t', 'i_'),
            (' = 0, flood', ''), ('t+1', 'i_'), (' > 0, ', ''), ('ŷ', 'i'), ('t', 'i_'),
            (' ≠ No flood} / #{', ''), ('t', 'i'), (' : flood', ''), ('t', 'i_'),
            (' = 0, flood', ''), ('t+1', 'i_'), (' > 0}', ''),
        ],
    ],
    '8',
    'Macro-F1 aggregates per-class F1, and onset recall ensures a model earns credit only when it catches the start of a new flood rather than coasting on already-ongoing floods.',
)

add_subheading('4.1 Part A Event Severity Classification')
add_body('Across 873 Central India flood events (698 train, 175 test, 4 classes), random forest achieved the top Macro-F1 of 0.323, followed by balanced gradient boosting (0.310), unweighted gradient boosting (0.298), and decision tree (0.277), outperforming the 0.250 random-chance baseline.')
add_figure('chart_part_a_windows.png', 'Figure 3', 'Part A pre-flood rainfall window comparison across T1d, T3d, T7d, T10d, and combined windows (n = 873).', width_in=5.7)

add_subheading('4.2 Part B Next-Day Forecast, 3-Class Merge and Basin Impact')
add_body('In the 5-class daily setup, Low (49 test days), Moderate (33), and High (20) are too rare for trees to separate reliably, keeping Macro-F1 between 0.209 and 0.256. Merging those three intermediate classes into one Flood tier (102 test days) lifts random forest Macro-F1 by 90% (from 0.254 to 0.483) and unweighted gradient boosting from 0.256 to 0.483. Including one-hot encoded Basin features further raised random forest 3-class Macro-F1 from 0.477 to 0.483 and improved new onset recall from 53.4% to 56.2%.')
part_b_rows = [
    ['Decision Tree (balanced)', '0.209', '0.366', '40.4%', '7.7%', '93.2%'],
    ['Random Forest (balanced)', '0.254', '0.483', '48.7%', '18.9%', '56.2%'],
    ['Gradient Boosting (unweighted)', '0.256', '0.483', '33.9%', '29.1%', '27.4%'],
    ['Gradient Boosting (balanced)', '0.233', '0.397', '53.9%', '10.7%', '95.9%'],
]
add_table_caption('Table 3', 'Part B model comparison across 5-class and 3-class test setups (2012-2019, n = 8,326).')
add_booktabs_table(
    headers=['Model', '5-Class Macro-F1', '3-Class Macro-F1', 'Severe Recall', 'Severe Precision', 'New Onset Recall'],
    rows=part_b_rows,
    col_widths=[2.00, 0.96, 0.96, 0.96, 0.98, 1.04],
    highlight_row=1,
)
add_body('The comparison highlights a major operational trade-off. Although unweighted gradient boosting matches random forest on 3-class Macro-F1 (0.483), it detects only 27.4% of new flood starts (missing 53 of 73 onset transitions). Applying balanced sample weights raises gradient boosting new flood onset recall to 95.9% (70 of 73 transitions) and lifts severe recall to 53.9%, trading off lower severe precision (10.7%). Random forest maintains the strongest overall balance across Macro-F1 (0.483) and severe F1 (0.272), correctly identifying 112 of 230 severe flood days.')
add_figure('chart_models.png', 'Figure 4', 'Part B model comparison showing 5-class vs 3-class Macro-F1 (left) and all-flood vs new-onset recall (right).', width_in=6.0)
add_figure('chart_confusion_3class.png', 'Figure 5', 'Random forest 3-class confusion matrix on 8,326 test days (2012-2019), capturing 112 of 230 severe flood days.', width_in=4.2)

add_subheading('4.3 Multi-Day Rainfall Window Ablation and Feature Drivers')
add_body('Retraining Part B models with one rainfall window at a time alongside fixed weather (T2M, RH2M, month) and spatial inputs (latitude, longitude, Basin) confirms that multi-day rainfall accumulation steadily improves skill. Random forest Macro-F1 rises from 0.454 (1-day) to 0.455 (3-day), 0.464 (7-day), and 0.468 (15-day), reaching 0.483 when all windows are combined, while severe recall rises from 35.7% to 48.7%. Feature importance scores rank relative humidity RH2M (15.1%), 15-day rain (12.2%), 7-day rain (12.1%), and 3-day rain (10.7%) as the top random forest predictors.')
window_rows = [
    ['1-day (t0, t-1)', '0.371', '0.454', '35.7%', '0.379', '93.2%'],
    ['3-day cumulative', '0.356', '0.455', '38.7%', '0.377', '94.5%'],
    ['7-day cumulative', '0.361', '0.464', '45.2%', '0.382', '94.5%'],
    ['15-day cumulative', '0.367', '0.468', '45.2%', '0.375', '90.4%'],
    ['All windows combined', '0.366', '0.483', '48.7%', '0.397', '95.9%'],
]
add_table_caption('Table 4', 'Part B rainfall time-window ablation study (3-class test set, n = 8,326).')
add_booktabs_table(
    headers=['Rainfall window subset', 'DT Macro-F1', 'RF Macro-F1', 'RF Severe Recall', 'Bal. GB Macro-F1', 'Bal. GB Onset Recall'],
    rows=window_rows,
    col_widths=[1.85, 0.90, 0.90, 1.05, 1.05, 1.15],
    highlight_row=4,
)
add_figure('chart_windows.png', 'Figure 6', 'Part B rainfall time-window comparison showing steady gains from multi-day cumulative rainfall.', width_in=5.7)
add_figure('chart_importance.png', 'Figure 7', 'Feature importance distribution for 3-class random forest and balanced gradient boosting.', width_in=5.7)

# ------------------------------------------------------------------
# 5. Discussion, Limitations, and Future Scope
# ------------------------------------------------------------------
add_section_heading('5. Discussion, Limitations, and Future Scope')

add_subheading('5.1 Discussion')
add_body('Several challenges in the data and in the modeling choices are instructive.')
add_bullet('Missing daily river gauge readings', 'INDOFLOODS records event peak stages rather than continuous daily gauge water levels, which caps random forest severe precision at 18.9% and forces the pipeline to compensate with multi-day cumulative rainfall and relative humidity as proxies for catchment saturation.')
add_bullet('Sparse intermediate severity classes', 'In the 5-class daily test set, Low (49 rows), Moderate (33), and High (20) lack enough examples for stable splits, which traps Macro-F1 around 0.254; merging them into a single Flood tier lifts random forest Macro-F1 to 0.483 while preserving Severe as a dedicated danger tier.')
add_bullet('Unweighted vs balanced gradient boosting', 'Unweighted gradient boosting matches random forest on 3-class Macro-F1 (0.483) but detects only 27.4% of new flood starts; inverse-frequency sample weights raise new flood onset recall to 95.9% (70 of 73 transitions) at the cost of lower severe precision (10.7%).')

add_subheading('5.2 Limitations')
add_body('The 5-class daily test set is dominated by non-flood days (7,994 of 8,326), and the sparse intermediate tiers limit the stability of individual tree models. The NASA POWER data use a 0.5-degree spatial grid, which smooths localized cloudbursts.')

add_subheading('5.3 Future Scope')
add_bullet('Integrate daily CWC river water levels', 'Adding yesterday\'s actual river stage and rate of rise alongside cumulative rainfall will reduce false alarms.')
add_bullet('Upgrade to high-resolution IMD rainfall grids', 'Replacing the 0.5-degree satellite estimates with 0.25-degree IMD station-gridded rainfall will better capture intense localized storms.')
add_bullet('Probability threshold calibration', 'Tuning decision thresholds per river basin and adding upstream-to-downstream gauge lag features can turn this prototype into a practical operational warning tool.')

# ------------------------------------------------------------------
# 6. Conclusion
# ------------------------------------------------------------------
add_section_heading('6. Conclusion')
add_body('In summary, the pipeline shows that strictly causal multi-day cumulative rainfall windows, combined with inverse-frequency balancing and a 3-class merge, deliver the strongest empirical results: the 3-class merge lifts random forest Macro-F1 from 0.254 to 0.483, sample-weighted gradient boosting reaches 95.9% new flood onset recall, and the window ablation shows steady gains from multi-day cumulative rainfall.')

# ------------------------------------------------------------------
# References
# ------------------------------------------------------------------
add_section_heading('References')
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
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.12
    add_run_styled(p, ref, size=9.5, color=INK)

doc.save(OUT_DOCX)
print('Saved', OUT_DOCX)
