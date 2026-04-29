"""
generate_slides.py — Generate PowerPoint presentation for broadband benchmark project.

Usage
-----
    python analysis/generate_slides.py          # from project root
    python generate_slides.py                   # from analysis/ directory

Output
------
    results/broadband_presentation.pptx

Slides
------
  01  Title
  02  The Question (with motivation chart)
  03  Three Platforms, Three Architectures (methodology table)
  04  Experimental Design
  05  Data & Challenges
  06  Chart 01 — All 88 Measurements
  07  Chart 02 — Time Series
  08  Chart 03 — Distributions
  09  Chart 04 — Summary Statistics
  10  Chart 05 — Discrepancy Analysis
  11  Key Findings
  12  Conclusion
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE

RESULTS_DIR = Path(__file__).parent.parent / 'results'
OUTPUT_PATH = RESULTS_DIR / 'broadband_presentation.pptx'

# ---------------------------------------------------------------------------
# Slide dimensions — widescreen 16:9
# ---------------------------------------------------------------------------
W = Inches(13.333)
H = Inches(7.5)

# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
BG_DARK      = RGBColor(0x17, 0x20, 0x2A)   # deep navy
BG_LIGHT     = RGBColor(0xF8, 0xF9, 0xFA)   # near white
ACCENT       = RGBColor(0x2E, 0x86, 0xC1)   # medium blue
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
MID_GRAY     = RGBColor(0x77, 0x88, 0x99)
DARK_TEXT    = RGBColor(0x17, 0x20, 0x2A)
LIGHT_RULE   = RGBColor(0xDD, 0xE6, 0xEF)
DARK_RULE    = RGBColor(0x2E, 0x3E, 0x50)

# Platform colors (mirror data_loader.py)
C_OOKLA_CLI  = RGBColor(0xE6, 0x7E, 0x22)
C_OOKLA_BIN  = RGBColor(0x92, 0x2B, 0x21)
C_MLAB       = RGBColor(0x1A, 0x52, 0x76)
C_NETFLIX    = RGBColor(0xE5, 0x09, 0x14)

# Subdued versions for dark-slide body text
PALE_BLUE    = RGBColor(0xA9, 0xCC, 0xE3)
DIM_BLUE     = RGBColor(0x77, 0x99, 0xBB)


# ---------------------------------------------------------------------------
# Low-level primitives
# ---------------------------------------------------------------------------

def _blank_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])   # blank layout


def _set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(slide, left, top, width, height, fill_color: RGBColor):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, left, top, width, height,
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


def _rounded_rect(slide, left, top, width, height, fill_color: RGBColor):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height,
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


def _text(slide, text, left, top, width, height,
          size=16, bold=False, italic=False,
          color: RGBColor = WHITE,
          align=PP_ALIGN.LEFT, wrap=True):
    txb = slide.shapes.add_textbox(left, top, width, height)
    tf  = txb.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txb


def _para(tf, text, size=14, bold=False, italic=False,
          color: RGBColor = DARK_TEXT,
          align=PP_ALIGN.LEFT,
          space_before=0, space_after=4, indent_level=0):
    """Append a paragraph to an existing text frame."""
    p = tf.add_paragraph()
    p.alignment   = align
    p.level       = indent_level
    if space_before:
        p.space_before = Pt(space_before)
    if space_after:
        p.space_after  = Pt(space_after)
    if not text:
        return p
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return p


def _multiline(slide, paras, left, top, width, height, wrap=True):
    """
    Create a textbox with multiple styled paragraphs.

    Each element of `paras` is a dict accepted by _para(), plus an optional
    key 'first' (bool) for the initial paragraph which uses tf.paragraphs[0].
    """
    txb = slide.shapes.add_textbox(left, top, width, height)
    tf  = txb.text_frame
    tf.word_wrap = wrap

    first = True
    for d in paras:
        text          = d.get('text', '')
        size          = d.get('size', 14)
        bold          = d.get('bold', False)
        italic        = d.get('italic', False)
        color         = d.get('color', DARK_TEXT)
        align         = d.get('align', PP_ALIGN.LEFT)
        space_before  = d.get('space_before', 0)
        space_after   = d.get('space_after', 4)
        indent_level  = d.get('level', 0)

        if first:
            p = tf.paragraphs[0]
            p.alignment = align
            p.level     = indent_level
            if space_before: p.space_before = Pt(space_before)
            if space_after:  p.space_after  = Pt(space_after)
            if text:
                run = p.add_run()
                run.text = text
                run.font.size   = Pt(size)
                run.font.bold   = bold
                run.font.italic = italic
                run.font.color.rgb = color
            first = False
        else:
            _para(tf, text, size=size, bold=bold, italic=italic,
                  color=color, align=align,
                  space_before=space_before, space_after=space_after,
                  indent_level=indent_level)

    return txb


def _add_image_centered(slide, path, top, avail_height, left_margin=Inches(0.2)):
    """
    Embed chart image, sized to fit within avail_height, centered horizontally.
    """
    if not Path(path).exists():
        return None
    pic = slide.shapes.add_picture(str(path), left_margin, top, height=avail_height)
    # Center
    new_left = int((W - pic.width) / 2)
    pic.left = max(int(left_margin), new_left)
    # If wider than slide, constrain by width instead
    if pic.left < int(left_margin):
        slide.shapes._spTree.remove(pic._element)
        margin = int(left_margin)
        pic = slide.shapes.add_picture(str(path), margin, int(top),
                                        width=int(W - margin * 2))
        pic.top = int(top + (avail_height - pic.height) / 2)
    return pic


# ---------------------------------------------------------------------------
# Shared header for content slides
# ---------------------------------------------------------------------------

def _content_header(slide, title, subtitle=None):
    """Top accent stripe + bold title + optional italic subtitle."""
    _rect(slide, Inches(0), Inches(0), W, Inches(0.06), ACCENT)
    _text(slide, title,
          left=Inches(0.45), top=Inches(0.1),
          width=Inches(12.4), height=Inches(0.72),
          size=22, bold=True, color=DARK_TEXT)
    _rect(slide, Inches(0.45), Inches(0.83), Inches(12.4), Inches(0.025), LIGHT_RULE)
    body_top = Inches(0.88)
    if subtitle:
        _text(slide, subtitle,
              left=Inches(0.45), top=body_top,
              width=Inches(12.4), height=Inches(0.38),
              size=11, italic=True, color=MID_GRAY)
        body_top = Inches(1.28)
    return body_top


def _dark_header(slide, title):
    """Header for dark-background slides."""
    _rect(slide, Inches(0), Inches(0), W, Inches(0.06), ACCENT)
    _text(slide, title,
          left=Inches(0.5), top=Inches(0.1),
          width=Inches(12.3), height=Inches(0.72),
          size=26, bold=True, color=WHITE)
    _rect(slide, Inches(0.5), Inches(0.83), Inches(12.3), Inches(0.025), DARK_RULE)


# ---------------------------------------------------------------------------
# SLIDE 01 — Title
# ---------------------------------------------------------------------------

def _slide_title(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_DARK)

    # Top accent stripe
    _rect(slide, Inches(0), Inches(0), W, Inches(0.07), ACCENT)

    # Platform color bars at the bottom
    bar_labels = [
        ('Ookla',         C_OOKLA_BIN),
        ('M-Lab (NDT7)',  C_MLAB),
        ('Netflix',       C_NETFLIX),
    ]
    bar_w = W / 3
    for i, (label, color) in enumerate(bar_labels):
        x = int(bar_w * i)
        _rect(slide, x, int(H - Inches(0.55)), int(bar_w), int(Inches(0.55)), color)
        _text(slide, label,
              left=x, top=int(H - Inches(0.55)),
              width=int(bar_w), height=int(Inches(0.55)),
              size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # Thin separator above bars
    _rect(slide, Inches(0), int(H - Inches(0.6)), W, Inches(0.04), DARK_RULE)

    # Main title
    _text(slide,
          'Benchmarking Broadband:',
          left=Inches(0.8), top=Inches(1.55),
          width=Inches(11.7), height=Inches(1.15),
          size=46, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # Subtitle
    _text(slide,
          'Analyzing the Variability in Public Internet Speed Tests',
          left=Inches(0.8), top=Inches(2.75),
          width=Inches(11.7), height=Inches(1.0),
          size=24, color=PALE_BLUE, align=PP_ALIGN.CENTER)

    # Thin divider
    _rect(slide, Inches(3.8), Inches(3.9), Inches(5.7), Inches(0.03), DARK_RULE)

    # Author line
    _text(slide,
          'Tans Rosen   |   ITEP   |   April 2026',
          left=Inches(0.8), top=Inches(4.05),
          width=Inches(11.7), height=Inches(0.55),
          size=16, color=DIM_BLUE, align=PP_ALIGN.CENTER)

    return slide


# ---------------------------------------------------------------------------
# SLIDE 02 — The Question
# ---------------------------------------------------------------------------

def _slide_question(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_LIGHT)
    body_top = _content_header(slide, 'Why Don\'t Speed Tests Agree?')

    # Left column — motivating text
    left_w = Inches(5.1)
    paras = [
        {'text': 'Same connection.  Same moment.  Three answers.',
         'size': 16, 'bold': True, 'color': DARK_TEXT, 'space_after': 10},
        {'text': '',  'size': 7},
        {'text': 'March 27, 2026  —  Spectrum NYC  —  ~30-second test window',
         'size': 11, 'italic': True, 'color': MID_GRAY, 'space_after': 8},
        {'text': '',  'size': 4},
        {'text': '790 Mbps',
         'size': 28, 'bold': True, 'color': C_NETFLIX, 'space_after': 0},
        {'text': 'Netflix Fast.com',
         'size': 11,  'color': MID_GRAY, 'space_after': 8},
        {'text': '585 Mbps',
         'size': 28, 'bold': True, 'color': C_OOKLA_BIN, 'space_after': 0},
        {'text': 'Ookla (speedtest)',
         'size': 11,  'color': MID_GRAY, 'space_after': 8},
        {'text': '302 Mbps',
         'size': 28, 'bold': True, 'color': C_MLAB, 'space_after': 0},
        {'text': 'M-Lab (NDT7)',
         'size': 11,  'color': MID_GRAY, 'space_after': 14},
        {'text': '',  'size': 6},
        {'text': 'Is this network variation or measurement artifact?',
         'size': 13.5, 'bold': True, 'color': DARK_TEXT, 'space_after': 5},
        {'text': 'Hypothesis: the discrepancy is structural — driven by '
                 'server selection, TCP threading strategy, and protocol design.',
         'size': 11.5, 'italic': True, 'color': MID_GRAY, 'space_after': 0},
    ]
    _multiline(slide, paras,
               left=Inches(0.45), top=body_top,
               width=left_w, height=Inches(6.4))

    # Right column — motivation chart
    chart_path = RESULTS_DIR / '00_motivation.png'
    if chart_path.exists():
        pic = slide.shapes.add_picture(
            str(chart_path),
            int(Inches(5.65)), int(body_top),
            height=int(Inches(6.35)),
        )

    return slide


# ---------------------------------------------------------------------------
# SLIDE 03 — Methodology Table
# ---------------------------------------------------------------------------

def _slide_methodology(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_LIGHT)
    _content_header(slide, 'Three Platforms, Three Architectures')

    # Table data: row 0 = headers, rows 1-N = properties
    rows_data = [
        ('',                  'Ookla',                       'M-Lab (NDT7)',               'Netflix Fast.com'),
        ('CLI Tool',          'speedtest  v1.2.0',           'ndt7-client  v0.10.1',       'fast-cli  v5.2.0'),
        ('TCP Streams',       'Multiple parallel streams',   'Single stream',              'Multiple adaptive streams'),
        ('Server Pool',       '3rd-party hosts\n(large global network)',
                                                              'M-Lab infrastructure\nnodes',
                                                                                            'Netflix CDN\n(same servers as streaming)'),
        ('Server Selection',  'Auto — nearest by ping\n(picks any host on network)',
                                                              'Auto — nearest\nM-Lab node', 'Fixed — Netflix CDN\n(no user control)'),
        ('Optimizes For',     'Best-case throughput\nto fastest available server',
                                                              'Available capacity\nunder controlled load',
                                                                                            'Real CDN delivery\nthroughput'),
        ('Buffer Bloat',      '✗  (not reported)',           '✗  (not reported)',          '✓  (unique to Fast.com)'),
    ]

    n_rows, n_cols = len(rows_data), 4
    tbl_left   = Inches(0.42)
    tbl_top    = Inches(0.93)
    tbl_width  = Inches(12.5)
    tbl_height = Inches(6.42)

    table = slide.shapes.add_table(
        n_rows, n_cols, tbl_left, tbl_top, tbl_width, tbl_height,
    ).table

    # Column widths (must sum to tbl_width)
    col_widths = [Inches(2.3), Inches(3.4), Inches(3.4), Inches(3.4)]
    for j, w in enumerate(col_widths):
        table.columns[j].width = w

    header_bg   = [BG_DARK, C_OOKLA_BIN, C_MLAB, C_NETFLIX]
    prop_bg     = RGBColor(0xEC, 0xF0, 0xF4)

    for r, row_data in enumerate(rows_data):
        for c, cell_text in enumerate(row_data):
            cell = table.cell(r, c)
            cell.text = cell_text

            tf = cell.text_frame
            tf.word_wrap = True
            p   = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT

            if not p.runs:
                run = p.add_run()
            else:
                run = p.runs[0]

            if r == 0:
                # Header row
                run.font.size  = Pt(13)
                run.font.bold  = True
                run.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_bg[c]
            elif c == 0:
                # Property name column
                run.font.size  = Pt(12)
                run.font.bold  = True
                run.font.color.rgb = DARK_TEXT
                cell.fill.solid()
                cell.fill.fore_color.rgb = prop_bg
            else:
                run.font.size  = Pt(11.5)
                run.font.bold  = False
                run.font.color.rgb = DARK_TEXT
                alt = RGBColor(0xFF, 0xFF, 0xFF) if r % 2 == 1 else RGBColor(0xF5, 0xF8, 0xFB)
                cell.fill.solid()
                cell.fill.fore_color.rgb = alt

    return slide


# ---------------------------------------------------------------------------
# SLIDE 04 — Experimental Design
# ---------------------------------------------------------------------------

def _slide_design(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_LIGHT)
    body_top = _content_header(slide, 'Experimental Design')

    # Left column — bullet points
    bullets = [
        ('Automated collection via macOS launchd agent',
         True, 15.5, DARK_TEXT, 0, 6),
        ('Daily test runs  ·  March 27 – April 13, 2026',
         False, 12.5, MID_GRAY, 1, 2),
        ('Tests triggered at consistent times; no concurrent network activity',
         False, 12.5, MID_GRAY, 1, 10),

        ('Three CLI tools — one per platform',
         True, 15.5, DARK_TEXT, 0, 6),
        ('speedtest  v1.2.0  (Ookla)',
         False, 12.5, MID_GRAY, 1, 2),
        ('ndt7-client  v0.10.1  (M-Lab / NDT7)',
         False, 12.5, MID_GRAY, 1, 2),
        ('fast-cli  v5.2.0  (Netflix Fast.com)',
         False, 12.5, MID_GRAY, 1, 10),

        ('Three metrics per run',
         True, 15.5, DARK_TEXT, 0, 6),
        ('Download speed (Mbps)',
         False, 12.5, MID_GRAY, 1, 2),
        ('Upload speed (Mbps)',
         False, 12.5, MID_GRAY, 1, 2),
        ('Latency — round-trip time (ms)',
         False, 12.5, MID_GRAY, 1, 2),
        ('Buffer bloat (ms) — Netflix Fast.com only',
         False, 12.5, MID_GRAY, 1, 10),

        ('Data pipeline',
         True, 15.5, DARK_TEXT, 0, 6),
        ('Raw JSON output per run → consolidated to all_runs.csv',
         False, 12.5, MID_GRAY, 1, 2),
        ('88 usable measurements from 141 attempted runs',
         False, 12.5, MID_GRAY, 1, 0),
    ]

    paras = []
    for text, bold, size, color, level, sa in bullets:
        prefix = '' if level == 0 else '  •  '
        paras.append({
            'text': prefix + text,
            'bold': bold, 'size': size, 'color': color,
            'space_after': sa,
        })

    _multiline(slide, paras,
               left=Inches(0.5), top=body_top,
               width=Inches(7.8), height=Inches(6.3))

    # Right column — data pipeline flow diagram
    pipeline = [
        ('launchd agent\n(daily trigger)',            ACCENT),
        ('collect_*.py scripts\n(3 platforms)',        RGBColor(0x1E, 0x8B, 0x4A)),
        ('JSON outputs\n(one file per run)',           C_OOKLA_CLI),
        ('all_runs.csv\n(consolidated log)',           RGBColor(0x6C, 0x35, 0x83)),
        ('analysis/\ngenerate_all.py',                RGBColor(0x17, 0x74, 0x74)),
    ]

    box_w   = Inches(3.3)
    box_h   = Inches(0.82)
    box_x   = Inches(9.55)
    gap     = Inches(0.28)
    start_y = Inches(1.1)

    for i, (label, color) in enumerate(pipeline):
        y = start_y + i * (box_h + gap)
        shape = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
            box_x, y, box_w, box_h,
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        tf = shape.text_frame
        tf.word_wrap = True
        p  = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = label
        run.font.size  = Pt(11)
        run.font.bold  = True
        run.font.color.rgb = WHITE

        if i < len(pipeline) - 1:
            arrow_y = int(y + box_h)
            _text(slide, '▼',
                  left=box_x, top=arrow_y,
                  width=box_w, height=gap,
                  size=13, color=MID_GRAY, align=PP_ALIGN.CENTER)

    return slide


# ---------------------------------------------------------------------------
# SLIDE 05 — Data & Challenges
# ---------------------------------------------------------------------------

def _slide_data(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_LIGHT)
    body_top = _content_header(
        slide,
        '141 Attempted Runs  ·  88 Usable Measurements',
        subtitle='37% of runs produced no measurement — breakdown below',
    )

    # Success rate stat blocks
    stats = [
        ('Ookla',         '50%', '25 / 50 runs', C_OOKLA_BIN),
        ('M-Lab (NDT7)',  '71%', '32 / 45 runs', C_MLAB),
        ('Netflix',       '61%', '28 / 46 runs', C_NETFLIX),
    ]

    col_w   = Inches(3.5)
    gap     = Inches(0.55)
    start_x = Inches(0.55)
    top_y   = body_top

    for i, (name, pct, detail, color) in enumerate(stats):
        x = start_x + i * (col_w + gap)
        # Platform label
        _text(slide, name,
              left=x, top=top_y,
              width=col_w, height=Inches(0.48),
              size=14, bold=True, color=color, align=PP_ALIGN.CENTER)
        # Big percentage
        _text(slide, pct,
              left=x, top=top_y + Inches(0.46),
              width=col_w, height=Inches(1.1),
              size=52, bold=True, color=color, align=PP_ALIGN.CENTER)
        # Detail label
        _text(slide, 'success rate  (' + detail + ')',
              left=x, top=top_y + Inches(1.54),
              width=col_w, height=Inches(0.38),
              size=11, italic=True, color=MID_GRAY, align=PP_ALIGN.CENTER)

    divider_y = body_top + Inches(2.05)
    _rect(slide, Inches(0.55), divider_y, Inches(12.2), Inches(0.025), LIGHT_RULE)

    # Failure modes + tool-switch note
    body2_top = divider_y + Inches(0.12)
    left_paras = [
        {'text': 'Primary failure modes:',
         'size': 13, 'bold': True, 'color': DARK_TEXT, 'space_after': 5},
        {'text': '  •  HTTP 403 rate-limiting by Speedtest.net servers (Ookla, Mar 13–23)',
         'size': 12, 'color': MID_GRAY, 'space_after': 3},
        {'text': '  •  DNS resolution failures / internet outages (all platforms, multi-day gaps)',
         'size': 12, 'color': MID_GRAY, 'space_after': 3},
        {'text': '  •  Chrome / Puppeteer crashes in fast-cli (Netflix, Mar 16–20)',
         'size': 12, 'color': MID_GRAY, 'space_after': 14},
        {'text': 'Ookla tool switch (March 23):',
         'size': 13, 'bold': True, 'color': DARK_TEXT, 'space_after': 5},
        {'text': '  The repeated 403 errors from  speedtest-cli  (Python CLI, v2.1.3) prompted a switch '
                 'to Ookla\'s official  speedtest  binary (v1.2.0) on March 23.',
         'size': 12, 'color': MID_GRAY, 'space_after': 4},
        {'text': '  Both tools are from Ookla — but the binary uses a different server-selection algorithm '
                 'and reports substantially different results. Both series appear separately in all charts.',
         'size': 12, 'italic': True, 'color': MID_GRAY, 'space_after': 0},
    ]
    _multiline(slide, left_paras,
               left=Inches(0.55), top=body2_top,
               width=Inches(12.2), height=Inches(4.0))

    return slide


# ---------------------------------------------------------------------------
# SLIDE 06-10 — Chart slides
# ---------------------------------------------------------------------------

def _slide_chart(prs, title, chart_path, subtitle=None):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_LIGHT)
    body_top = _content_header(slide, title, subtitle=subtitle)

    avail_h = H - body_top - Inches(0.1)
    _add_image_centered(slide, chart_path, body_top, avail_h)

    return slide


# ---------------------------------------------------------------------------
# SLIDE 11 — Key Findings
# ---------------------------------------------------------------------------

def _slide_findings(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_DARK)
    _dark_header(slide, 'Key Findings')

    findings = [
        ('1',
         'Platform disagreement is large, persistent, and systematic.',
         'Mean cross-platform spread on any matched day: 313 Mbps.  Maximum observed: 873 Mbps.'),
        ('2',
         'The discrepancy is methodological — not network-based.',
         'All platforms track the same network-level changes while maintaining consistent platform offsets.'),
        ('3',
         'Server selection is the dominant driver of Ookla\'s variance.',
         'Mar 14: Ookla reported 52 Mbps (Angola Cables server) while Netflix measured 190 Mbps on the same connection.'),
        ('4',
         'Upload speed is the most reliable cross-platform metric.',
         'All platforms agreed within 3–5 Mbps on upload across every network context tested.'),
        ('5',
         'Tool version matters — even within the same platform.',
         'speedtest-cli mean: 199 Mbps vs. official speedtest binary mean: 470 Mbps on the same Spectrum connection.'),
    ]

    start_y  = Inches(1.0)
    row_h    = Inches(1.08)

    for i, (num, header, detail) in enumerate(findings):
        y = start_y + i * row_h

        # Number
        _text(slide, num,
              left=Inches(0.5), top=y + Inches(0.14),
              width=Inches(0.5), height=Inches(0.55),
              size=21, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

        # Finding header
        _text(slide, header,
              left=Inches(1.1), top=y + Inches(0.06),
              width=Inches(11.6), height=Inches(0.44),
              size=14.5, bold=True, color=WHITE)

        # Detail
        _text(slide, detail,
              left=Inches(1.1), top=y + Inches(0.48),
              width=Inches(11.6), height=Inches(0.44),
              size=11.5, color=PALE_BLUE)

        # Thin separator (except after last row)
        if i < len(findings) - 1:
            sep_y = y + row_h - Inches(0.05)
            _rect(slide, Inches(1.1), sep_y, Inches(11.6), Inches(0.015),
                  DARK_RULE)

    return slide


# ---------------------------------------------------------------------------
# SLIDE 12 — Conclusion
# ---------------------------------------------------------------------------

def _slide_conclusion(prs):
    slide = _blank_slide(prs)
    _set_bg(slide, BG_DARK)
    _dark_header(slide, 'Conclusion')

    # Central thesis
    _text(slide,
          '"Speed test platforms disagree because they measure different things."',
          left=Inches(0.5), top=Inches(1.0),
          width=Inches(12.3), height=Inches(0.85),
          size=20, bold=True, italic=True,
          color=PALE_BLUE, align=PP_ALIGN.CENTER)

    _rect(slide, Inches(2.0), Inches(1.92), Inches(9.3), Inches(0.025), DARK_RULE)

    # Three-column: what each platform actually answers
    answers = [
        ('Ookla',          C_OOKLA_BIN,
         '"What\'s the best-case throughput\nto a nearby third-party server?"'),
        ('M-Lab (NDT7)',   C_MLAB,
         '"What\'s your available capacity\nunder fair, controlled conditions?"'),
        ('Netflix Fast.com', C_NETFLIX,
         '"How fast can you actually stream\nfrom Netflix\'s own CDN?"'),
    ]

    col_w   = Inches(4.0)
    gap     = Inches(0.22)
    start_x = Inches(0.5)
    q_top   = Inches(2.1)

    for i, (name, color, question) in enumerate(answers):
        x = start_x + i * (col_w + gap)
        _text(slide, name,
              left=x, top=q_top,
              width=col_w, height=Inches(0.45),
              size=14, bold=True, color=color, align=PP_ALIGN.CENTER)
        _text(slide, question,
              left=x, top=q_top + Inches(0.45),
              width=col_w, height=Inches(0.9),
              size=12, italic=True,
              color=RGBColor(0xCC, 0xDD, 0xEE), align=PP_ALIGN.CENTER)

    _rect(slide, Inches(0.5), Inches(3.62), Inches(12.3), Inches(0.025), DARK_RULE)

    # Implication section
    _text(slide, 'Implication',
          left=Inches(0.5), top=Inches(3.72),
          width=Inches(12.3), height=Inches(0.44),
          size=15, bold=True, color=WHITE)

    impl_paras = [
        {'text': 'Choose your measurement instrument based on what you want to know:',
         'size': 13, 'color': PALE_BLUE, 'space_after': 5},
        {'text': '  •  Consumer disputes / ISP marketing claims  →  Ookla (best-case baseline)',
         'size': 12, 'color': RGBColor(0xA9, 0xCC, 0xE3), 'space_after': 4},
        {'text': '  •  Regulatory policy / fair-use capacity assessment  →  M-Lab NDT7',
         'size': 12, 'color': RGBColor(0xA9, 0xCC, 0xE3), 'space_after': 4},
        {'text': '  •  Streaming quality / real-world CDN delivery  →  Netflix Fast.com',
         'size': 12, 'color': RGBColor(0xA9, 0xCC, 0xE3), 'space_after': 0},
    ]
    _multiline(slide, impl_paras,
               left=Inches(0.5), top=Inches(4.17),
               width=Inches(12.3), height=Inches(2.0))

    _rect(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.025), DARK_RULE)
    _text(slide, 'Questions?',
          left=Inches(0.5), top=Inches(6.72),
          width=Inches(12.3), height=Inches(0.55),
          size=17, bold=True, color=MID_GRAY, align=PP_ALIGN.CENTER)

    return slide


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H

    _slide_title(prs)
    _slide_question(prs)
    _slide_methodology(prs)
    _slide_design(prs)
    _slide_data(prs)
    _slide_chart(prs,
        'All 88 Measurements — Individual Test Runs',
        RESULTS_DIR / '01_all_data_overview.png',
        subtitle='Each point = one speed test run; no aggregation. Background shading = network context.')
    _slide_chart(prs,
        'Platform Performance Over Time',
        RESULTS_DIR / '02_time_series.png',
        subtitle='Daily medians — multi-run days (Mar 13, Mar 23) collapsed to one point per platform.')
    _slide_chart(prs,
        'Performance Distributions by Platform',
        RESULTS_DIR / '03_distributions.png',
        subtitle='Box plots (IQR + 1.5× whiskers) with jittered individual measurements overlaid.')
    _slide_chart(prs,
        'Summary Statistics and Run Reliability',
        RESULTS_DIR / '04_summary_stats.png',
        subtitle='Mean ± 1 SD (top row); success rates and download statistics table (bottom row).')
    _slide_chart(prs,
        'Platform Discrepancy Analysis',
        RESULTS_DIR / '05_discrepancy_analysis.png',
        subtitle='Head-to-head · discrepancy bars · Ookla tool version comparison · Netflix buffer bloat.')
    _slide_findings(prs)
    _slide_conclusion(prs)

    prs.save(str(OUTPUT_PATH))
    print(f'Saved: {OUTPUT_PATH}')
    print(f'Slides: {len(prs.slides)}')


if __name__ == '__main__':
    main()
