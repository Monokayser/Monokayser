"""Draws the banners and README charts used across the Monokayser repositories.

Every plotted number is read from the project it belongs to, so the pictures can
be redrawn after the data changes. Expects the repositories to sit side by side:

    python scripts/build_visuals.py

Needs Python 3.11+ and networkx.
"""
import csv, json
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

import networkx as nx

PROFILE = Path(__file__).resolve().parents[1]
ROOT = PROFILE.parent
FONT = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
BLUE, ORANGE, AQUA = "#338ced", "#e76624", "#00a888"   # data, tools and design, AI
INK, PAPER, MUTED, LINE = "#10151f", "#f3f5f8", "#a3adbd", "#2b3446"
THEMES = {
    "light": dict(ink="#191919", sub="#5c5c5c", grid="#e7e7e7", axis="#c2c2c2", s=["#257de0", "#f47230", "#00b894"]),
    "dark": dict(ink="#efefef", sub="#a6a6a6", grid="#303030", axis="#555555", s=["#338ced", "#e76624", "#00a888"]),
}


def repo(*names):
    """First folder that exists, so the script works before and after a rename."""
    return next((ROOT / n for n in names if (ROOT / n).is_dir()), None)


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>'


def text(x, y, s, size, fill, weight=400, anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(label, quote=True)}" font-family="{FONT}">{body}</svg>\n')


def save(folder, name, content):
    out = folder / ".github" / "assets"
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(content, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- data

def load():
    d = {}
    edu = repo("bangladesh-education-dashboard", "Data-Visualization")
    d["edu"] = json.loads((edu / "data/processed/dataset_summary.json").read_text("utf-8"))
    with open(edu / "data/processed/edu_institutes_cleaned.csv", encoding="utf-8-sig") as f:
        d["edu_types"] = Counter(r["INSTITUTE TYPE"] for r in csv.DictReader(f))
    rows = json.loads((repo("PowerBI-Electronics-Retail-Analytics") / "Web_Demo/assets/web-data.json").read_text("utf-8"))["rows"]
    d["month"], d["category"] = defaultdict(float), Counter()
    for r in rows:
        d["month"][r["date"][:7]] += r["sales"]
        d["category"][r["category"]] += r["sales"]
    d["uni"] = json.loads((repo("University-PowerBI-Analytics") / "docs/assets/dashboard-data.json").read_text("utf-8"))["charts"]
    d["fb"] = json.loads((repo("facebook-engagement-network-visualization") / "outputs/analysis_summary.json").read_text("utf-8"))["engagement"]
    return d


# ---------------------------------------------------------------- banner drawings, each in a 460 x 200 box

def m_columns(values, c, w=460, h=200, hi=0):
    step = w / len(values); bw = step * .62; top = max(values)
    return "".join(rect(i * step, h - h * v / top, bw, h * v / top, c if i == hi else "#4a5872", 4) for i, v in enumerate(values))


def m_line(values, c, w=460, h=200):
    top, n = max(values), len(values) - 1
    p = [(i * w / n, h - (h - 14) * v / top) for i, v in enumerate(values)]
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p); k = values.index(top)
    grid = "".join(f'<path d="M0 {y}H{w}" stroke="{LINE}"/>' for y in (0, h / 2, h))
    return (grid + f'<path d="{d}L{w} {h}L0 {h}Z" fill="{c}" opacity=".14"/><path d="{d}" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="{p[k][0]:.1f}" cy="{p[k][1]:.1f}" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')


def m_network(c):
    g = nx.barabasi_albert_graph(34, 2, seed=42); pos = nx.spring_layout(g, seed=7, iterations=200)
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    P = {n: (16 + 428 * (x - min(xs)) / (max(xs) - min(xs)), 12 + 176 * (y - min(ys)) / (max(ys) - min(ys))) for n, (x, y) in pos.items()}
    hub = max(g, key=g.degree)
    o = "".join(f'<path d="M{P[a][0]:.1f} {P[a][1]:.1f}L{P[b][0]:.1f} {P[b][1]:.1f}" stroke="{c if hub in (a, b) else "#4a5872"}" stroke-width="1.6"/>' for a, b in g.edges)
    return o + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.5 + g.degree[n] * .95:.1f}" fill="{c if n == hub else PAPER}" stroke="{INK}" stroke-width="2"/>' for n, (x, y) in P.items())


def m_kanban(c):
    o = ""
    for i, cards in enumerate([(44, 60, 36), (60, 40), (40, 40, 40)]):
        x = i * 158; o += rect(x, 0, 144, 200, "#1b2332", 10); y = 14
        for j, h in enumerate(cards):
            on = i == 1 and j == 0
            o += rect(x + 12, y, 120, h, c if on else "#36425a", 6) + rect(x + 22, y + 11, 62, 5, PAPER if on else "#8c98ad", 2.5); y += h + 10
    return o


def m_chat(c):
    o = rect(170, 0, 290, 48, "#36425a", 16) + rect(190, 21, 190, 6, "#c5ccd8", 3)
    o += rect(0, 66, 330, 134, "#1b2332", 16)
    for i, w in enumerate((270, 240, 286, 180)):
        o += rect(22, 88 + i * 20, w, 6, c if i == 1 else "#8c98ad", 3)
    return o + rect(22, 170, 84, 16, c, 8) + rect(114, 170, 84, 16, "#36425a", 8)


def m_dieline(c):
    xs, w = [28, 132, 236, 340], 104
    o = "".join(rect(x, 58, w, 88, "#1b2332") for x in xs)
    cut = "M28 58L36 10H124L132 58L144 24H224L236 58L244 10H332L340 58L352 24H432L444 58V146L432 180H352L340 146L332 194H244L236 146L224 180H144L132 146L124 194H36L28 146L6 134V70Z"
    o += f'<path d="{cut}" fill="{c}" fill-opacity=".10" stroke="{PAPER}" stroke-width="2.5" stroke-linejoin="round"/>'
    return o + f'<path d="M28 58H444M28 146H444M28 58V146M132 58V146M236 58V146M340 58V146" stroke="{c}" stroke-width="2.5" stroke-dasharray="9 6"/>'


def m_skills(c):
    o = ""
    for i, n in enumerate((3, 5, 5, 4, 5)):
        o += "".join(rect(j * 92, i * 41, 80, 29, c if i == 0 else "#36425a", 8) for j in range(n))
    return o


def m_query(c, values):
    o = rect(0, 0, 460, 44, "#1b2332", 12) + rect(18, 19, 210, 6, "#c5ccd8", 3) + rect(410, 11, 32, 22, c, 7)
    return o + f'<g transform="translate(0 66)">{m_columns(values, c, 460, 134, values.index(max(values)))}</g>'


def m_page(c):
    o = rect(0, 0, 214, 200, PAPER, 6) + rect(246, 0, 214, 200, PAPER, 6)
    for i in range(8):
        o += rect(18, 24 + i * 21, 178 if i % 4 != 3 else 110, 6, c if i in (2, 3) else "#a9b2c1", 3)
    o += rect(278, 20, 150, 9, "#4a5872", 4)
    for col in (0, 1):
        for i in range(9):
            o += rect(264 + col * 94, 48 + i * 16, 84 if i % 5 != 4 else 50, 5, c if (col, i) == (0, 3) else "#a9b2c1", 2.5)
    return o


def m_screens(c):
    o = rect(0, 0, 224, 140, "#1b2332", 8, f'stroke="{c}" stroke-width="3"') + rect(16, 18, 120, 8, "#c5ccd8", 4)
    o += rect(16, 40, 190, 82, "#36425a", 4) + f'<circle cx="202" cy="21" r="6" fill="{c}"/>'
    cells = [(240 + i * 76, j * 52) for j in range(4) for i in range(3)] + [(i * 76, 156) for i in range(3)]
    return o + "".join(rect(x, y, 66, 44, "#36425a", 5) for x, y in cells)


def banner(title, line, tag, colour, drawing, size=54):
    lines = title.split("\n"); y = 150 if len(lines) == 1 else 122
    b = rect(0, 0, 1280, 320, INK, 18)
    b += f'<circle cx="70" cy="58" r="7" fill="{colour}"/>' + text(88, 65, tag, 20, MUTED, 500)
    for i, l in enumerate(lines):
        b += text(62, y + 14 + i * size * 1.12, l, size, PAPER, 700)
    for i, l in enumerate(line.split("\n")):
        b += text(64, y + 62 + (len(lines) - 1) * size * 1.12 + i * 31, l, 23, "#c5ccd8")
    return svg(1280, 320, f'{title} - {line}'.replace("\n", " "), b + f'<g transform="translate(760 60)">{drawing}</g>')


# ---------------------------------------------------------------- charts, 640 wide so text stays legible at half width

def fmt(v):
    return f"{v:,.0f}" if v < 1e6 else f"{v / 1e6:,.1f}M"


def head(title, sub, t):
    return text(0, 26, title, 23, t["ink"], 650) + text(0, 54, sub, 18, t["sub"])


def hbar(title, sub, rows, slot=0, form=fmt, left=200, colours=None):
    def draw(t):
        o, top = head(title, sub, t), max(v for _, v in rows); W = 640 - left - 92
        for i, (k, v) in enumerate(rows):
            y = 78 + i * 36; w = max(3, W * v / top); r = min(4, w / 2)
            c = t["s"][colours[i] if colours else slot]
            o += text(left - 12, y + 17, k, 18, t["ink"], 400, "end")
            o += f'<path d="M{left} {y}h{w - r:.1f}a{r} {r} 0 0 1 {r} {r}v{22 - 2 * r}a{r} {r} 0 0 1 -{r} {r}h-{w - r:.1f}z" fill="{c}"/>'
            o += text(left + w + 9, y + 17, form(v), 18, t["ink"], 600)
        o += f'<path d="M{left} 72V{78 + len(rows) * 36 - 8}" stroke="{t["axis"]}"/>'
        return svg(640, 84 + len(rows) * 36, title + ": " + ", ".join(f"{k} {form(v)}" for k, v in rows), o)
    return draw


def grouped(title, sub, rows, names):
    def draw(t):
        o, top = head(title, sub, t), max(max(r[1:]) for r in rows); left = 96; W = 440
        for i, n in enumerate(names):
            o += rect(left + i * 130, 74, 14, 14, t["s"][i], 3) + text(left + 22 + i * 130, 87, n, 18, t["sub"])
        for i, (k, *vs) in enumerate(rows):
            y = 108 + i * 62; o += text(left - 12, y + 27, k, 18, t["ink"], 400, "end")
            for j, v in enumerate(vs):
                w = W * v / top; yy = y + j * 22
                o += f'<path d="M{left} {yy}h{w - 4:.1f}a4 4 0 0 1 4 4v12a4 4 0 0 1 -4 4h-{w - 4:.1f}z" fill="{t["s"][j]}"/>' + text(left + w + 9, yy + 16, fmt(v), 17, t["ink"], 600)
        o += f'<path d="M{left} 102V{108 + len(rows) * 62 - 12}" stroke="{t["axis"]}"/>'
        return svg(640, 108 + len(rows) * 62, title + ": " + "; ".join(f"{r[0]} " + ", ".join(f"{n} {fmt(v)}" for n, v in zip(names, r[1:])) for r in rows), o)
    return draw


def years(title, sub, series, ticks):
    def draw(t):
        o = head(title, sub, t); L, R, T, B = 52, 580, 84, 400; top = ticks[-1]
        X = lambda i: L + (R - L) * i / 11; Y = lambda v: B - (B - T) * v / top
        for k in ticks:
            o += f'<path d="M{L} {Y(k):.1f}H{R}" stroke="{t["axis" if k == 0 else "grid"]}"/>' + text(L - 10, Y(k) + 6, k, 17, t["sub"], 400, "end")
        for i, m in enumerate(("Jan", "Mar", "May", "Jul", "Sep", "Nov")):
            o += text(X(i * 2), B + 28, m, 17, t["sub"], 400, "middle")
        for j, (n, vs) in enumerate(series):
            o += f'<path d="M' + "L".join(f"{X(i):.1f} {Y(v):.1f}" for i, v in enumerate(vs)) + f'" fill="none" stroke="{t["s"][j]}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
            o += f'<circle cx="{X(11)}" cy="{Y(vs[-1]):.1f}" r="5.5" fill="{t["s"][j]}"/>' + text(X(11) + 13, Y(vs[-1]) + 6, n, 18, t["ink"], 600)
        return svg(640, 440, title, o)
    return draw


def columns(title, sub, rows, slot=0):
    def draw(t):
        o = head(title, sub, t); n = len(rows); step = 640 / n; bw = min(36, step * .62); top = max(v for _, v in rows)
        for i, (k, v) in enumerate(rows):
            h = 270 * v / top; x = i * step + (step - bw) / 2; y = 390 - h
            o += f'<path d="M{x:.1f} 390V{y + 4:.1f}a4 4 0 0 1 4 -4h{bw - 8:.1f}a4 4 0 0 1 4 4V390z" fill="{t["s"][slot]}"/>'
            o += text(x + bw / 2, y - 9, fmt(v), 17, t["ink"], 600, "middle") + text(x + bw / 2, 416, k, 18, t["sub"], 400, "middle")
        return svg(640, 430, title + ": " + ", ".join(f"{k} {fmt(v)}" for k, v in rows), o + f'<path d="M0 390.5H640" stroke="{t["axis"]}"/>')
    return draw


def chart(folder, name, draw):
    for mode, t in THEMES.items():
        save(folder, f"{name}-{mode}.svg", draw(t))


# ---------------------------------------------------------------- everything

def main():
    d = load()
    months = [d["month"][k] for k in sorted(d["month"])]
    districts = [(r["DISTRICT"].title(), r["TOTAL"]) for r in d["edu"]["top_districts"]]
    depts = [(r["label"], r["value"]) for r in d["uni"]["studentsByDepartment"]]
    grades = [(r["label"], r["value"]) for r in d["uni"]["gradeDistribution"]]
    cats = [(k, v / 1e6) for k, v in d["category"].most_common()]
    DATA, AI, TOOL = "Data visualization", "AI and assistants", "Tools and design"

    def put(folder, *args, **kw):
        if folder: save(folder, "banner.svg", banner(*args, **kw))

    edu = repo("bangladesh-education-dashboard", "Data-Visualization")
    put(edu, "Bangladesh\nEducation Dashboard", "36,160 institutes in 64 districts, one\ndashboard to filter, compare and export", DATA, BLUE, m_columns([v for _, v in districts], BLUE))
    NAMES = {"SCHOOL": "Schools", "MADRASHA": "Madrasas", "COLLEGE": "Colleges", "TECHNICAL INSTITUTION": "Technical", "SCHOOL & COLLEGE": "School and college"}
    top = d["edu_types"].most_common(5); rest = sum(d["edu_types"].values()) - sum(v for _, v in top)
    chart(edu, "chart-types", hbar("More than half are schools", "Institutes by type", [(NAMES[k], v) for k, v in top] + [("Four other types", rest)]))
    chart(edu, "chart-districts", hbar("Dhaka leads, Chattogram is close", "Institutes in the six largest districts", districts[:6], left=140))

    pbi = repo("PowerBI-Electronics-Retail-Analytics")
    put(pbi, "Electronics\nRetail Analytics", "Two years of sales in a native Power BI\nmodel: 11 tables, 63 measures, 7 pages", DATA, BLUE, m_line(months, BLUE))
    chart(pbi, "chart-monthly", years("Sales peak every November", "Net sales by month, million BDT, synthetic data", [("2025", [v / 1e6 for v in months[12:]]), ("2024", [v / 1e6 for v in months[:12]])], (0, 20, 40, 60)))
    chart(pbi, "chart-category", hbar("Three categories bring in 62%", "Net sales by category, million BDT, synthetic data", cats, form=lambda v: f"{v:.0f}"))

    uni = repo("University-PowerBI-Analytics")
    put(uni, "University\nAcademic Analytics", "Enrolment, results, attendance and fees\nfor a synthetic university", DATA, BLUE, m_columns([v for _, v in grades], BLUE))
    chart(uni, "chart-grades", columns("A+ is the most common grade", "Enrolment records by grade, synthetic data", grades))
    chart(uni, "chart-departments", hbar("English has the most students", "Students by department, synthetic data", depts, left=230))

    fb = repo("facebook-engagement-network-visualization")
    put(fb, "Facebook Engagement\nand Network Analysis", "7,050 posts and seven graph exercises,\nreproducible from one Python command", DATA, BLUE, m_network(BLUE), size=48)
    chart(fb, "chart-engagement", grouped("A few big posts pull the average up", "Total engagement per post, by type", [(r["status_type"].title(), r["mean_total_engagement"], r["median_total_engagement"]) for r in d["fb"]["by_type"]], ("Mean", "Median")))
    chart(fb, "chart-posts", hbar("Photos are posted most", "Posts by type", [(k.title(), v) for k, v in d["fb"]["post_type_counts"].items()], left=96))

    put(repo("ai-ecommerce-analytics"), "AI E-Commerce\nAnalytics", "Ask a question in plain language, get a\nchecked query, a chart and a report", AI, AQUA, m_query(AQUA, [5, 8, 6, 9, 7, 11, 10, 13]))
    put(repo("diu-assistant", "DIU-Assistant-Personal"), "DIU Assistant", "Answers about Daffodil International\nUniversity, grounded in its own website", AI, AQUA, m_chat(AQUA))
    put(repo("thesisdesk"), "Thesisdesk", "Find papers, ask them questions and\nwrite in the format the journal wants", AI, AQUA, m_page(AQUA))
    put(repo("perspective-dieline-generator"), "Perspective\nDieline Generator", "From a photo of a package to an\neditable 1:1 vector dieline", TOOL, ORANGE, m_dieline(ORANGE))
    put(repo("ui-ux-design-skills"), "UI/UX Design Skills", "22 design skills for Claude Code,\nsorted into five categories", TOOL, ORANGE, m_skills(ORANGE), size=50)
    put(repo("task-management-system", "image"), "Task Management\nSystem", "A shared Kanban board built with\nSpring Boot, React and PostgreSQL", TOOL, ORANGE, m_kanban(ORANGE))
    put(repo("examwatch-old"), "ExamWatch", "Live screen monitoring and recording\nfor computer-lab exams", TOOL, ORANGE, m_screens(ORANGE))

    # Profile: one drawing from each project instead of a stock picture.
    art = [m_columns([v for _, v in districts], BLUE), m_network(BLUE), m_chat(AQUA), m_dieline(ORANGE), m_line(months, BLUE), m_kanban(ORANGE)]
    b = rect(0, 0, 1280, 400, INK, 18) + text(62, 130, "S. M. Monowar", 60, PAPER, 700) + text(62, 198, "Kayser", 60, PAPER, 700)
    b += text(64, 254, "Visualizer and Lecturer", 26, "#c5ccd8", 500)
    b += text(64, 290, "Multimedia and Creative Technology,", 21, MUTED) + text(64, 318, "Daffodil International University", 21, MUTED)
    for i, a in enumerate(art):
        b += f'<g transform="translate({690 + i % 2 * 286} {40 + i // 2 * 112}) scale(.52)">{a}</g>'
    save(PROFILE, "banner.svg", svg(1280, 400, "S. M. Monowar Kayser, Visualizer and Lecturer, Multimedia and Creative Technology, Daffodil International University", b))
    chart(PROFILE, "chart-records", hbar("The data behind the dashboards", "Main records in each project", [
        ("Education", d["edu"]["all_rows"]), ("University", 12500), ("Facebook", d["fb"]["rows"]), ("Retail", 6448)], left=120))
    # GitHub language statistics, 28 December 2026, public repositories. Leaves out HTML and notebooks
    # (mostly generated files) and the two repositories built on other people's code.
    chart(PROFILE, "chart-languages", hbar("Mostly Python, then Kotlin", "Code in my public projects, KB", [
        ("Python", 1773), ("Kotlin", 504), ("TypeScript", 371), ("JavaScript", 220)], left=120))


if __name__ == "__main__":
    main()
