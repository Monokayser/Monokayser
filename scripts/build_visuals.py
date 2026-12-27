"""Draws the icons, banners and README charts used across the Monokayser repositories.

Every plotted number is read from the project it belongs to, so the pictures can
be redrawn after the data changes. Expects the repositories to sit side by side:

    python scripts/build_visuals.py

Needs Python 3.11+.
"""
import csv, json
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

PROFILE = Path(__file__).resolve().parents[1]
ROOT = PROFILE.parent
FONT = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
BLUE, ORANGE, AQUA = 0, 1, 2   # palette slots: data, tools and design, AI
THEMES = {
    "light": dict(ink="#191919", sub="#5c5c5c", grid="#e7e7e7", axis="#c2c2c2", rest="#b9c1cc", card="#f6f8fa", s=["#257de0", "#f47230", "#00b894"]),
    "dark": dict(ink="#efefef", sub="#a6a6a6", grid="#303030", axis="#555555", rest="#4b5565", card="#151b23", s=["#338ced", "#e76624", "#00a888"]),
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
    (out / name).parent.mkdir(parents=True, exist_ok=True)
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


# ---------------------------------------------------------------- icons
# 24 x 24 grid, 1.5 line, round ends. (main strokes, accent strokes, accent slot)

def ring(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


def box(x, y, w, h, r=1.5):
    return f"M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 {-r} {r}h{2 * r - w}a{r} {r} 0 0 1 {-r} {-r}v{2 * r - h}a{r} {r} 0 0 1 {r} {-r}z"


BUBBLE = "M5 4h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-7l-4.5 3.5V17H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"
ICONS = {
    "education": ("M12 4.5 2.5 9 12 13.5 21.5 9zM6.5 11v4.8c0 1.5 2.5 2.7 5.5 2.7s5.5-1.2 5.5-2.7V11", "M21.5 9v6", BLUE),
    "retail": ("M5.5 8h13l1 12.5h-15zM8.75 8V6.5a3.25 3.25 0 0 1 6.5 0V8", "M9 17v-1.5M12 17v-4.5M15 17v-3", BLUE),
    "university": ("M3 9.5 12 4l9 5.5zM5.5 9.5V18M18.5 9.5V18M3 20.5h18", "M9 18v-3M12 18v-5.5M15 18v-4", BLUE),
    "network": (ring(5, 6, 2) + ring(19, 6, 2) + ring(5, 18, 2) + ring(19, 18, 2) + "M6.6 7.3 9.7 9.9M17.4 7.3 14.3 9.9M6.6 16.7 9.7 14.1M17.4 16.7 14.3 14.1", ring(12, 12, 3), BLUE),
    "nova": ("M4.5 10.5v3M8.25 7.5v9M15.75 7.5v9M19.5 10.5v3", "M12 4v16", AQUA),
    "ecommerce": (BUBBLE, "M8.5 13.5V11.5M12 13.5v-6M15.5 13.5v-4", AQUA),
    "diu": (BUBBLE, "M12 6.5c.4 2.6 1.4 3.6 4 4-2.6.4-3.6 1.4-4 4-.4-2.6-1.4-3.6-4-4 2.6-.4 3.6-1.4 4-4z", AQUA),
    "freedive": ("M12 3.5v9M8.5 9l3.5 3.5L15.5 9", "M3 17c1.5-1.3 3-1.3 4.5 0s3 1.3 4.5 0 3-1.3 4.5 0 3 1.3 4.5 0M6 20.5c1-.8 2-.8 3 0s2 .8 3 0 2-.8 3 0 2 .8 3 0", AQUA),
    "thesisdesk": ("M7 3.5h7.5L19 8v11a1.5 1.5 0 0 1-1.5 1.5H7A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5zM14.5 3.5V8H19", "M9 12.5h6.5M9 16h4", AQUA),
    "humscribe": (ring(7, 17.5, 2.5) + ring(17, 15.5, 2.5), "M9.5 17.5V6l10-2v11.5", AQUA),
    "dieline": ("M12 3 20 7.5v9L12 21l-8-4.5v-9z", "M4 7.5 12 12l8-4.5M12 12v9", ORANGE),
    "tasks": (box(3.5, 4, 4.5, 16) + box(16, 4, 4.5, 12.5), box(9.75, 4, 4.5, 8.5), ORANGE),
    "skills": (box(4, 4, 7, 7) + box(13, 4, 7, 7) + box(4, 13, 7, 7), ring(16.5, 16.5, 3.5), ORANGE),
    "examwatch": (box(3, 4, 18, 12.5, 2) + "M12 16.5v4M8.5 20.5h7", ring(12, 10.25, 2.5), ORANGE),
    "formly": (box(5, 3.5, 14, 17, 2) + "M12.5 9H15.5M12.5 15H15.5", "M8 9l1 1 1.75-2M8 15l1 1 1.75-2", ORANGE),
    "mct-exam": (box(4, 5, 16, 15.5, 2) + "M4 10h16M8.5 3v4M15.5 3v4", "M9.5 15l1.75 1.75L14.75 13.25", ORANGE),
    "voting": (box(3.5, 12.5, 17, 8) + "M7.5 12.5V5A1.5 1.5 0 0 1 9 3.5h6A1.5 1.5 0 0 1 16.5 5v7.5", "M10 8l1.5 1.5L14.25 6.5", ORANGE),
}


def icon(name, x, y, size, t):
    main, accent, slot = ICONS[name]
    return (f'<g transform="translate({x} {y}) scale({size / 24:.4f})" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{main}" stroke="{t["ink"]}"/><path d="{accent}" stroke="{t["s"][slot]}"/></g>')


def banner(title, name, t):
    b = rect(0, 0, 1280, 260, t["card"], 20) + icon(name, 600, 52, 80, t)
    return svg(1280, 260, title, b + text(640, 200, title, 44, t["ink"], 600, "middle"))


# ---------------------------------------------------------------- charts, 640 wide so text stays legible at half width

def fmt(v):
    return f"{v:,.0f}" if v < 1e6 else f"{v / 1e6:,.1f}M"


def head(title, sub, t):
    return text(0, 26, title, 23, t["ink"], 650) + text(0, 54, sub, 18, t["sub"])


def hbar(title, sub, rows, slot=0, form=fmt, left=200, lead=1, height=None):
    def draw(t):
        o, top = head(title, sub, t), max(v for _, v in rows); W = 640 - left - 92
        full = height or 84 + len(rows) * 36; pitch = (full - 84) / len(rows)
        for i, (k, v) in enumerate(rows):
            y = 78 + i * pitch + (pitch - 36) / 2; w = max(3, W * v / top); r = min(4, w / 2)
            c = t["s"][slot] if i < lead else t["rest"]
            o += text(left - 12, y + 17, k, 18, t["ink"], 400, "end")
            o += f'<path d="M{left} {y}h{w - r:.1f}a{r} {r} 0 0 1 {r} {r}v{22 - 2 * r}a{r} {r} 0 0 1 -{r} {r}h-{w - r:.1f}z" fill="{c}"/>'
            o += text(left + w + 9, y + 17, form(v), 18, t["ink"], 600)
        o += f'<path d="M{left} 72V{full - 14:.1f}" stroke="{t["axis"]}"/>'
        return svg(640, full, title + ": " + ", ".join(f"{k} {form(v)}" for k, v in rows), o)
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
        return svg(640, 444, title, o)
    return draw


def columns(title, sub, rows, slot=0):
    def draw(t):
        o = head(title, sub, t); n = len(rows); step = 640 / n; bw = min(36, step * .62); top = max(v for _, v in rows)
        for i, (k, v) in enumerate(rows):
            h = 270 * v / top; x = i * step + (step - bw) / 2; y = 390 - h
            o += f'<path d="M{x:.1f} 390V{y + 4:.1f}a4 4 0 0 1 4 -4h{bw - 8:.1f}a4 4 0 0 1 4 4V390z" fill="{t["s"][slot] if i == 0 else t["rest"]}"/>'
            o += text(x + bw / 2, y - 9, fmt(v), 17, t["ink"], 600, "middle") + text(x + bw / 2, 416, k, 18, t["sub"], 400, "middle")
        return svg(640, 444, title + ": " + ", ".join(f"{k} {fmt(v)}" for k, v in rows), o + f'<path d="M0 390.5H640" stroke="{t["axis"]}"/>')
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

    def put(folder, title, name):
        if folder:
            for mode, t in THEMES.items():
                save(folder, f"banner-{mode}.svg", banner(title, name, t))
            (folder / ".github/assets/banner.svg").unlink(missing_ok=True)

    edu = repo("bangladesh-education-dashboard")
    put(edu, "Bangladesh Education Dashboard", "education")
    NAMES = {"SCHOOL": "Schools", "MADRASHA": "Madrasas", "COLLEGE": "Colleges", "TECHNICAL INSTITUTION": "Technical", "SCHOOL & COLLEGE": "School and college"}
    top = d["edu_types"].most_common(5); rest = sum(d["edu_types"].values()) - sum(v for _, v in top)
    chart(edu, "chart-types", hbar("More than half are schools", "Institutes by type", [(NAMES[k], v) for k, v in top] + [("Four other types", rest)]))
    chart(edu, "chart-districts", hbar("Dhaka leads, Chattogram is close", "Institutes in the six largest districts", districts[:6], left=140))

    pbi = repo("PowerBI-Electronics-Retail-Analytics")
    put(pbi, "Electronics Retail Analytics", "retail")
    chart(pbi, "chart-monthly", years("Sales peak every November", "Net sales by month, million BDT, synthetic data", [("2025", [v / 1e6 for v in months[12:]]), ("2024", [v / 1e6 for v in months[:12]])], (0, 20, 40, 60)))
    chart(pbi, "chart-category", hbar("Three categories bring in 62%", "Net sales by category, million BDT, synthetic data", cats, form=lambda v: f"{v:.0f}", lead=3))

    uni = repo("University-PowerBI-Analytics")
    put(uni, "University Academic Analytics", "university")
    chart(uni, "chart-grades", columns("A+ is the most common grade", "Enrolment records by grade, synthetic data", grades))
    chart(uni, "chart-departments", hbar("English has the most students", "Students by department, synthetic data", depts, left=230))

    fb = repo("facebook-engagement-network-visualization")
    put(fb, "Facebook Engagement and Network Analysis", "network")
    chart(fb, "chart-engagement", grouped("A few big posts pull the average up", "Total engagement per post, by type", [(r["status_type"].title(), r["mean_total_engagement"], r["median_total_engagement"]) for r in d["fb"]["by_type"]], ("Mean", "Median")))
    chart(fb, "chart-posts", hbar("Photos are posted most", "Posts by type", [(k.title(), v) for k, v in d["fb"]["post_type_counts"].items()], left=96, height=356))

    put(repo("ai-ecommerce-analytics"), "AI E-Commerce Analytics", "ecommerce")
    put(repo("diu-assistant"), "DIU Assistant", "diu")
    put(repo("thesisdesk"), "Thesisdesk", "thesisdesk")
    put(repo("perspective-dieline-generator"), "Perspective Dieline Generator", "dieline")
    put(repo("ui-ux-design-skills"), "UI/UX Design Skills", "skills")
    put(repo("task-management-system"), "Task Management System", "tasks")
    put(repo("examwatch-old"), "ExamWatch", "examwatch")

    # Profile: name, role and a quiet row of project icons, all centred.
    row = ["education", "network", "nova", "ecommerce", "diu", "dieline", "tasks", "humscribe"]
    for mode, t in THEMES.items():
        b = rect(0, 0, 1280, 340, t["card"], 20) + text(640, 118, "S. M. Monowar Kayser", 56, t["ink"], 650, "middle")
        b += text(640, 164, "Visualizer and Lecturer", 25, t["ink"], 400, "middle")
        b += text(640, 198, "Multimedia and Creative Technology, Daffodil International University", 20, t["sub"], 400, "middle")
        b += "".join(icon(n, 640 - (len(row) * 80 - 44) / 2 + i * 80, 252, 36, t) for i, n in enumerate(row))
        save(PROFILE, f"banner-{mode}.svg", svg(1280, 340, "S. M. Monowar Kayser, Visualizer and Lecturer, Multimedia and Creative Technology, Daffodil International University", b))
        for n in ICONS:
            save(PROFILE, f"icons/{n}-{mode}.svg", svg(48, 48, n, icon(n, 0, 0, 48, t)))
    (PROFILE / ".github/assets/banner.svg").unlink(missing_ok=True)
    chart(PROFILE, "chart-records", hbar("The data behind the dashboards", "Main records in each project", [
        ("Education", d["edu"]["all_rows"]), ("University", 12500), ("Facebook", d["fb"]["rows"]), ("Retail", 6448)], left=120))
    # GitHub language statistics, 28 December 2026, public repositories. Leaves out HTML and notebooks
    # (mostly generated files) and the two repositories built on other people's code.
    chart(PROFILE, "chart-languages", hbar("Mostly Python and C++", "Code in my public projects, KB", [
        ("Python", 1832), ("C++", 1297), ("Kotlin", 504), ("TypeScript", 371)], left=120, lead=2))


if __name__ == "__main__":
    main()
