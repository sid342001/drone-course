#!/usr/bin/env python3
"""Build Drone_Course_Daily_Reference.pdf: one printable reference for the whole 30-day course.

Sources (edit these, then re-run): README.md, week1-4.md, HZ_READING_MAP.md, and the DAYS table below
(dates and workshop files per day). Printing is done by headless Google Chrome.

    pip install markdown pymdown-extensions      # once
    python3 tools/build_reference_pdf.py
"""

import datetime as dt
import html
import re
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "Drone_Course_Daily_Reference.pdf"
OUT_HTML = ROOT / "tools" / "_reference.html"
START = dt.date(2026, 11, 1)
DL = "~/Downloads"
HZ_PDF = f"{DL}/Richard_Hartley_Andrew_Zisserman-Multiple_View_Geometry_in_Computer_Vision-EN.pdf"
TELLO = f"{DL}/S5_b_code/S5_code_b/cv_workshop_complete/labs/tello_drone"
S = {n: f"{DL}/S{n}_code/cv_workshop_complete" for n in (1, 2, 3, 4, 5, 6)}
S5B = f"{DL}/S5_b_code/S5_code_b/cv_workshop_complete"
S7 = f"{DL}/S7_code (2)/cv_workshop_complete"

# Workshop / course files to open each day: (path, what to look at)
FILES = {
    1: [(f"{S[1]}/notebooks/S1_pinhole_camera_model.ipynb", "P1 (4x4 transform)"),
        (f"{S[2]}/notebooks/S2_camera_calibration.ipynb", "Marker Olympics: invert_T, Event 1 & 2 chains")],
    2: [(f"{S[1]}/notebooks/S1_pinhole_camera_model.ipynb", "P9, P21: redo without HELP cells"),
        (f"{S[2]}/notebooks/S2_camera_calibration.ipynb", "P2"),
        (f"{S[2]}/labs/s2_viz.py", "projection_explorer()"),
        (f"{S[2]}/notebooks/calib_main.npz", "your phone K (for the FOV plot)")],
    3: [(f"{S[2]}/notebooks/S2_camera_calibration.ipynb", "P3, P22, Live calibration"),
        (f"{S[2]}/labs/s2_calibrate.py", "calibration script"),
        (f"{S[2]}/labs/board.png", "print the 9x6 board"),
        (f"{S[2]}/labs/phonecam.py", "phone as a camera")],
    4: [("~/drone-course/ros2_ws/src/", "create package dc_basics")],
    5: [("~/drone-course/ros2_ws/src/", "dc_basics + new dc_interfaces")],
    6: [("~/drone-course/labs/calib.npz", "your Day 3 calibration -> CameraInfo"),
        (f"{S[2]}/labs/phonecam.py", "optional phone stream")],
    7: [(f"{S[4]}/notebooks/S4_aruco.ipynb", "P19 (a)-(d), Live section"),
        (f"{S[4]}/labs/s4_aruco_pose.py", "detection + IPPE reference"),
        (f"{S[4]}/labs/marker_7.png", "print it")],
    8: [("(your own photos)", "two photos of a planar poster")],
    9: [(f"{S[3]}/notebooks/S3_gtsam.ipynb", "Beat the Optimizer part 2, P12"),
        (f"{S[3]}/labs/s3_viz.py", "cost landscape helpers")],
    10: [(f"{S[3]}/notebooks/S3_gtsam.ipynb", "Relay Rematch, Step 3 (Huber)")],
    11: [(f"{S[3]}/notebooks/S3_gtsam.ipynb", "P18, Relay Rematch steps 1-2"),
         (f"{S[3]}/labs/s3_gtsam_intro.py", "minimal GTSAM program")],
    12: [(f"{S[5]}/notebooks/S5_multi_marker_pnp.ipynb", "P20, P14, Games 1-3"),
         (f"{S[5]}/labs/s5_multimarker_pose.py", "multi-marker PnP"),
         (f"{S[5]}/labs/s5_grid.json", "pad / grid layout"),
         (f"{S[5]}/labs/s5_games.py", "AR cube, Marker Detective")],
    13: [(f"{S[5]}/notebooks/S5_multi_marker_pnp.ipynb", "Experiment: GTSAM marker positions, steps 1-5"),
         (f"{S5B}/notebooks/S5B_session.ipynb", "steps 3-5b"),
         (f"{S5B}/notebooks/wall_photos.npz", "your real wall photos"),
         (f"{S5B}/notebooks/wall_map.json", "workshop map to compare against"),
         (f"{S5B}/labs/wall_mapper.py", "how the graph is built"),
         (f"{S5B}/labs/navmap.py", "_fit_rigid (Kabsch)")],
    14: [(f"{TELLO}/localization/live_pose_multi.py", "live multi-marker pose"),
         (f"{TELLO}/common/aruco_pose.py", "map corners -> solvePnP input"),
         (f"{S5B}/notebooks/S5B_session.ipynb", "step 6 (live position)")],
    15: [("(your own photos)", "two desk photos ~20 cm apart + one flat poster pair")],
    16: [("(Day 15 photos)", "+ an ArUco marker in view for metric scale")],
    17: [("TUM RGB-D freiburg1_xyz", "RGB images + groundtruth.txt (or your own video)")],
    18: [(f"{TELLO}/common/pose_fusion.py", "workshop KF: find state, F, Q, H, R"),
         (f"{S7}/labs/dronesim.py", "docstring: Tello latency / frame drops")],
    19: [(f"{S7}/labs/example_room.json", "room layout to copy into SDF"),
         (f"{S7}/labs/dronesim.py", "how the room & markers are built")],
    20: [(f"{TELLO}/simulation/check_camera.py", "rendered pose vs ground truth idea")],
    21: [("~/drone-course/notes/", "your Week 3 notes")],
    22: [(f"{S7}/notebooks/S7_sim_navigation.ipynb", "Lab 0 (0.1-0.7)"),
          (f"{S7}/labs/tuning.py", "step_test, grade, full_test"),
          (f"{DL}/S7_code/sim_setup/gympybullets_sim_setup/SIM_SETUP_GUIDE.md", "if the sim env breaks")],
    23: [("~/PX4-Autopilot", "clone the evening before")],
    24: [(f"{S7}/notebooks/S7_sim_navigation.ipynb", "Lab A (body-frame velocity, yaw wrap)")],
    25: [(f"{S[6]}/notebooks/S6_path_planning.ipynb", "P23"),
          (f"{S[6]}/labs/s6_path_planning.py", "inflate, grid_search, free_line, shortcut"),
          (f"{S7}/notebooks/S7_sim_navigation.ipynb", "Lab B (3D grid, 26-neighbour A*)"),
          (f"{TELLO}/obstacle_avoidance/astar_planner.py", "real-drone planner")],
    26: [(f"{S[6]}/labs/s6_path_planning.py", "rrt(), shortcut()")],
    27: [(f"{S[4]}/notebooks/S4_aruco.ipynb", "P19 (height, sigma_Z)"),
          (f"{S[5]}/labs/pad.png", "landing-pad texture")],
    28: [(f"{S7}/notebooks/S7_sim_navigation.ipynb", "Wrap-up text (replace truth by markers + KF)"),
          (f"{TELLO}/common/pose_fusion.py", "compare with EKF2's approach")],
    29: [(f"{TELLO}/obstacle_avoidance/obstacle_nav.py", "state machine + event log model"),
          (f"{TELLO}/config/nav_config.yaml", "one YAML for all parameters")],
    30: [("~/drone-course/bags/", "your capstone bags + .ulg logs")],
}


def parse_days():
    """{day: (title, body_md)} and {week: (title, intro_md)} from week1-4.md."""
    days, weeks = {}, {}
    for w in range(1, 5):
        text = (ROOT / f"week{w}.md").read_text()
        parts = re.split(r"^## Day (\d+) · (.+)$", text, flags=re.M)
        intro = parts[0]
        title = re.search(r"^# (.+)$", intro, re.M).group(1)
        intro = re.sub(r"^# .+$", "", intro, count=1, flags=re.M)
        intro = re.sub(r"^HZ book and PDF page numbers.*$", "", intro, flags=re.M)
        weeks[w] = (title, intro)
        for i in range(1, len(parts), 3):
            days[int(parts[i])] = (parts[i + 1].strip(), parts[i + 2], w)
    return days, weeks


def parse_hz_map():
    """{day: [(section, book_pp, pdf_pp, mode, why)]} and the 'chapters for later' markdown."""
    text = (ROOT / "HZ_READING_MAP.md").read_text()
    rows = {}
    for line in text.splitlines():
        m = re.match(r"^\| (\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", line)
        if m:
            rows.setdefault(int(m.group(1)), []).append(m.groups()[1:])
    later = text.split("## Chapters left for later", 1)[1].split("\n", 1)[1]   # drop the rest of the heading line
    return rows, later


def section(md_text, heading):
    """The body of '## heading' up to the next '## ' heading."""
    m = re.search(rf"^## {re.escape(heading)}.*?$(.*?)(?=^## |\Z)", md_text, re.M | re.S)
    return m.group(1) if m else ""


LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def md(text):
    text = re.sub(r"^---\s*$", "", text, flags=re.M)
    # Python-Markdown needs a blank line between a paragraph (e.g. "**Read (40 min)**") and a list that follows it
    lines, prev = [], ""
    for line in text.splitlines():
        if LIST_ITEM.match(line) and prev.strip() and not LIST_ITEM.match(prev) and not prev.startswith((" ", "\t")):
            lines.append("")
        lines.append(line)
        prev = line
    text = "\n".join(lines)
    text = text.replace("➕", '<span class="opt">optional</span>')
    # tab_length=3: the course files nest list content under "1. " (3 columns); superfences allows code inside lists
    out = markdown.markdown(text, extensions=["tables", "pymdownx.superfences", "sane_lists"], tab_length=3)
    out = re.sub(r'<a href="(?!http)[^"]*">(.*?)</a>', r"\1", out)      # local .md links are meaningless on paper
    return out


def inline(text):
    return md(text).removeprefix("<p>").removesuffix("</p>")


def glance(day, hz_rows):
    date = START + dt.timedelta(days=day - 1)
    rows = hz_rows.get(day, [])
    if rows:
        hz = "".join(
            f"<tr><td>{inline(s)}</td><td class=n>{html.escape(b)}</td><td class='n pdf'>{html.escape(p)}</td>"
            f"<td><span class='mode {m.split()[0].lower()}'>{html.escape(m)}</span></td><td class=why>{inline(y)}</td></tr>"
            for s, b, p, m, y in rows)
        hz = ("<table class=hz><thead><tr><th>HZ section</th><th>Book pp.</th><th>PDF pp.</th><th>Mode</th>"
              f"<th>Why today</th></tr></thead><tbody>{hz}</tbody></table>")
    else:
        hz = "<p class=muted>No Zisserman reading today: the <b>Read</b> block below lists the docs/papers.</p>"
    files = "".join(f"<li><code>{html.escape(p)}</code><span class=what> — {html.escape(w)}</span></li>"
                    for p, w in FILES.get(day, []))
    return f"""
<div class=glance>
  <div class=gl-row><div class=gl-k>Date</div><div>{date:%A, %d %B %Y} &nbsp;·&nbsp; 2 h: read ~40 min · lab ~70 min · checkpoint 10 min</div></div>
  <div class=gl-row><div class=gl-k>From the book</div><div>{hz}</div></div>
  <div class=gl-row><div class=gl-k>Files to open</div><div><ul class=files>{files}</ul></div></div>
</div>"""


CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm;
  @bottom-left { content: "Drone Autonomy in 30 Days · Daily Reference"; font: 7.5pt 'Noto Sans'; color: #8a8f98; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt 'Noto Sans'; color: #8a8f98; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --ink:#1d2330; --muted:#6b7280; --accent:#1f5fae; --accent-soft:#e8f0fb; --rule:#d9dee6; --code:#f4f6f9; --warn:#a15c00; }
* { box-sizing: border-box; }
body { font-family: 'Noto Sans', sans-serif; font-size: 9.3pt; line-height: 1.45; color: var(--ink); background: #fff; margin: 0; }
h1, h2, h3 { line-height: 1.2; margin: 0; }
code, pre { font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace; font-size: 8.1pt; }
code { background: var(--code); padding: 0 3px; border-radius: 3px; word-break: break-word; }
pre { background: var(--code); border: 1px solid var(--rule); border-radius: 5px; padding: 7px 9px; white-space: pre-wrap; word-break: break-word; line-height: 1.35; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 9px; font-size: 8.5pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { text-align: left; background: #eef1f5; font-weight: 600; }
th, td { border: 1px solid var(--rule); padding: 3px 6px; vertical-align: top; }
p { margin: 4px 0 6px; } ul, ol { margin: 3px 0 7px; padding-left: 20px; } li { margin: 1.5px 0; }
.opt { display: inline-block; font-size: 6.8pt; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; color: var(--warn); border: 1px solid #e5c48f; background: #fff7ea; border-radius: 3px; padding: 0 3px; vertical-align: 1px; }
.muted { color: var(--muted); }
.page { page-break-before: always; }

/* cover */
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; }
.cover .kicker { color: var(--accent); font-weight: 700; letter-spacing: .12em; text-transform: uppercase; font-size: 9pt; }
.cover h1 { font-size: 30pt; margin: 10px 0 8px; letter-spacing: -.01em; }
.cover .sub { font-size: 12.5pt; color: #3c4453; max-width: 150mm; }
.cover .meta { margin-top: 26px; border-top: 2px solid var(--ink); padding-top: 12px; display: grid; grid-template-columns: 34mm 1fr; gap: 5px 10px; font-size: 9.5pt; }
.cover .meta b { color: var(--muted); font-weight: 600; }

h2.part { font-size: 17pt; border-bottom: 2px solid var(--ink); padding-bottom: 5px; margin-bottom: 10px; }
h2.part small { display: block; font-size: 9pt; color: var(--accent); letter-spacing: .1em; text-transform: uppercase; margin-bottom: 3px; }
.prose h2 { font-size: 12pt; margin: 12px 0 5px; } .prose h3 { font-size: 10.5pt; margin: 10px 0 4px; }

/* calendar */
table.cal td.d { font-weight: 700; width: 9mm; text-align: center; }
table.cal td.date { white-space: nowrap; width: 24mm; color: #3c4453; }
table.cal tr.wk td { background: var(--accent-soft); font-weight: 700; color: var(--accent); }
table.cal td.hzc { color: var(--muted); font-size: 7.8pt; width: 52mm; }
.box { width: 3.2mm; height: 3.2mm; border: 1.2px solid #5b6372; border-radius: 1px; display: inline-block; }

/* day */
.dayhead { display: flex; align-items: baseline; gap: 10px; border-bottom: 2px solid var(--ink); padding-bottom: 5px; margin-bottom: 8px; }
.dayhead .num { background: var(--ink); color: #fff; font-weight: 700; font-size: 10pt; padding: 3px 8px; border-radius: 4px; white-space: nowrap; }
.dayhead h2 { font-size: 15pt; flex: 1; }
.dayhead .wk { font-size: 8pt; color: var(--muted); white-space: nowrap; }
.glance { border: 1px solid #c9d6ea; background: #f7faff; border-radius: 6px; padding: 7px 9px; margin-bottom: 9px; page-break-inside: avoid; }
.gl-row { display: grid; grid-template-columns: 25mm 1fr; gap: 8px; padding: 3px 0; }
.gl-row + .gl-row { border-top: 1px dashed #c9d6ea; }
.gl-k { font-weight: 700; color: var(--accent); font-size: 8.2pt; text-transform: uppercase; letter-spacing: .05em; padding-top: 2px; }
table.hz { margin: 0; background: #fff; } table.hz td.n { white-space: nowrap; } table.hz td.pdf { font-weight: 700; color: var(--accent); }
table.hz td.why { color: #4b5363; }
.mode { font-size: 7.4pt; font-weight: 700; padding: 0 4px; border-radius: 3px; white-space: nowrap; }
.mode.read { background: #e3f3e7; color: #23683a; } .mode.skim { background: #f0f1f4; color: #5b6372; } .mode.re-read { background: #fff3dc; color: #8a5a00; }
ul.files { list-style: none; padding: 0; margin: 0; } ul.files li { margin: 1px 0; } ul.files code { font-size: 7.6pt; }
.what { color: var(--muted); font-size: 8.2pt; }
.daybody p strong:first-child { color: var(--accent); }
.daybody p:has(+ ul), .daybody p:has(+ ol), .daybody p:has(+ table), .daybody p:has(+ pre) { break-after: avoid; }
.daybody li:not(:has(pre)) { break-inside: avoid; }
.daybody pre { font-size: 7pt; line-height: 1.3; }
.daybody pre code { font-size: 7pt; }
.done { margin-top: 10px; border-top: 1px solid var(--rule); padding-top: 6px; font-size: 8.5pt; color: var(--muted); page-break-inside: avoid; }
.done span { display: inline-block; margin-right: 22px; }
.line { display: inline-block; width: 38mm; border-bottom: 1px solid #9aa1ad; }
"""


def build():
    days, weeks = parse_days()
    hz_rows, later = parse_hz_map()
    readme = (ROOT / "README.md").read_text()
    end = START + dt.timedelta(days=29)

    out = [f"<!doctype html><html lang=en><head><meta charset=utf-8><title>Drone Autonomy in 30 Days — Daily Reference</title><style>{CSS}</style></head><body>"]

    # cover
    out.append(f"""
<section class=cover>
  <div class=kicker>Daily reference · Geometry → Estimation → ROS 2 → Gazebo → PX4</div>
  <h1>Drone Autonomy in 30 Days</h1>
  <div class=sub>What to do every day, which pages of Hartley &amp; Zisserman to read, which workshop files to open, the lab, the pass/fail check, and the questions to answer from memory.</div>
  <div class=meta>
    <b>Dates</b><span>{START:%a %d %b} – {end:%a %d %b %Y} · 2 hours a day · Python only</span>
    <b>Book</b><span>Hartley &amp; Zisserman, <i>Multiple View Geometry in Computer Vision</i>, 2nd ed.<br><code>{html.escape(HZ_PDF)}</code><br><b style="color:var(--accent)">PDF page = book page + 18</b></span>
    <b>Workshop</b><span>IIIT-H <i>3D Computer Vision &amp; Geometry</i>, Sessions S1–S7 + Tello code, in <code>~/Downloads/S*_code/</code></span>
    <b>Stack</b><span>Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic · PX4 SITL · OpenCV · GTSAM · NumPy/SciPy</span>
    <b>Repo</b><span><code>~/drone-course</code> · github.com/sid342001/drone-course</span>
  </div>
</section>""")

    # how to use + calendar
    cal = []
    for d in range(1, 31):
        title, _, w = days[d]
        if d == 1 or days[d - 1][2] != w:
            cal.append(f"<tr class=wk><td colspan=5>{html.escape(weeks[w][0])}</td></tr>")
        date = START + dt.timedelta(days=d - 1)
        secs = ", ".join(dict.fromkeys(re.match(r"[A-Z]?\d+(\.\d+)*", s.replace("**", "")).group(0)
                                       for s, *_ in hz_rows.get(d, []) if re.match(r"[A-Z]?\d", s.replace("**", ""))))
        cal.append(f"<tr><td class=d>{d}</td><td class=date>{date:%a %d %b}</td><td>{html.escape(title)}</td>"
                   f"<td class=hzc>{secs or '—'}</td><td style='width:7mm;text-align:center'><span class=box></span></td></tr>")
    out.append(f"""
<section class="page prose">
  <h2 class=part><small>Start here</small>How to use this reference</h2>
  <p>Every day has the same three blocks. Keep the order: reading first, so the lab is applying something you just derived.</p>
  <table><thead><tr><th style="width:24mm">Block</th><th style="width:18mm">Time</th><th>What</th></tr></thead><tbody>
    <tr><td><b>Read</b></td><td>35–40 min</td><td>The HZ pages in the day's <i>From the book</i> table (go straight to the <b>PDF page</b>), plus the docs or papers in the <b>Read</b> block. <span class="mode read">Read</span> = pen and paper, derive the key results. <span class="mode skim">Skim</span> = know what's there. <span class="mode re-read">Re-read</span> = revisit.</td></tr>
    <tr><td><b>Lab</b></td><td>65–75 min</td><td>Code in <code>~/drone-course/labs/</code> or <code>ros2_ws/src/</code>. Every lab ends with an <b>Acceptance</b> check. A day is done when that check passes, not when you've read it.</td></tr>
    <tr><td><b>Checkpoint</b></td><td>10 min</td><td>Answer the questions in <code>notes/dayNN.md</code> without looking. Anything you can't answer becomes the first 10 minutes of tomorrow.</td></tr>
  </tbody></table>
  <p><span class=opt>optional</span> marks extras: skip them on a tight day. Fell behind? Days 7, 14, 21 and 30 have slack for catching up.</p>
  <h2>The month at a glance</h2>
  <table class=cal><thead><tr><th>Day</th><th>Date</th><th>Topic</th><th>HZ sections</th><th>Done</th></tr></thead><tbody>{''.join(cal)}</tbody></table>
</section>""")

    # setup
    out.append(f"""<section class="page prose"><h2 class=part><small>Before Day 1</small>Environment</h2>{md(section(readme, 'Environment'))}</section>""")

    # weeks and days
    for w in range(1, 5):
        wtitle, wintro = weeks[w]
        out.append(f"<section class='page prose'><h2 class=part><small>Week {w}</small>{html.escape(wtitle.split('·', 1)[-1].strip())}</h2>{md(wintro)}"
                   f"<h2>This week</h2><ul>{''.join(f'<li><b>Day {d}</b> ({(START + dt.timedelta(days=d-1)):%a %d %b}) — {html.escape(days[d][0])}</li>' for d in sorted(days) if days[d][2] == w)}</ul></section>")
        for d in sorted(k for k in days if days[k][2] == w):
            title, body, _ = days[d]
            out.append(f"""
<section class="page prose">
  <div class=dayhead><span class=num>DAY {d}</span><h2>{html.escape(title)}</h2><span class=wk>Week {w}</span></div>
  {glance(d, hz_rows)}
  <div class=daybody>{md(body)}</div>
  <div class=done><span>Acceptance passed <span class=box></span></span><span>Checkpoint answered <span class=box></span></span><span>Date finished <span class=line></span></span></div>
</section>""")

    # appendices
    out.append(f"<section class='page prose'><h2 class=part><small>Appendix A</small>Zisserman chapters left for later</h2>"
               f"<p>Page numbers: book pp. / PDF pp. (PDF = book + 18).</p>{md(later)}</section>")
    out.append(f"<section class='page prose'><h2 class=part><small>Appendix B</small>Extra reading (all optional)</h2>{md(section(readme, 'Extra reading'))}</section>")
    out.append("</body></html>")

    OUT_HTML.write_text("\n".join(out))
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(OUT_PDF)


if __name__ == "__main__":
    sys.exit(build())
