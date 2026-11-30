"""Render the independently authored lessons as static GitHub Pages files."""

import argparse
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def read_part(path):
    rows = []
    module = None
    chapter = None
    for number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        kind, *fields = row.split("|")
        expected = {"part": 3, "module": 2, "chapter": 2, "lesson": 5, "lab": 2}
        if kind not in expected or len(fields) != expected[kind] or not all(fields):
            raise ValueError(f"{path}:{number}: malformed {kind} record")
        if kind == "module":
            module, _ = fields
            chapter = None
        elif kind == "chapter":
            chapter, _ = fields
        rows.append((kind, fields, module, chapter))
    if [line[0] for line in rows].count("part") != 1 or rows[0][0] != "part":
        raise ValueError(f"{path}: one part header must come first")
    return rows


def render_page(title, heading, subtitle, active, parts, body, sidebar="", demo=False):
    links = []
    for slug, label, _ in parts:
        current = ' aria-current="page"' if slug == active else ""
        links.append(f'<a href="{slug}.html"{current}>{escape(label)}</a>')
    extra = '<script src="experiment.js" defer></script>' if demo else ""
    overview_current = ' aria-current="page"' if active == "index" else ""
    layout = "page-grid" if sidebar else "page-grid single"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Quant Research Lab</title>
<link rel="stylesheet" href="course.css">
{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="masthead-inner">
    <a class="brand" href="index.html">Quant Research Lab</a>
    <a href="https://snowch.github.io/labs/">Books, Labs &amp; Courses</a>
  </div>
</header>
<nav class="topnav" aria-label="Course parts">
  <a href="index.html"{overview_current}>Overview</a>{"".join(links)}
</nav>
<main id="main">
<header class="intro">
  <h1>{escape(heading)}</h1>
  <p>{escape(subtitle)}</p>
</header>
<div class="{layout}">
{sidebar}
<div class="content">{body}</div>
</div>
</main>
<footer><a href="https://github.com/snowch/quant-research-lab">Course source on GitHub</a></footer>
</body>
</html>
"""


DEMO = """<section class="experiment" aria-labelledby="experiment-title">
<h3 id="experiment-title">Run the null search in your browser</h3>
<p>Each trial generates fresh normal test scores under the null. The training search picks the largest absolute score, while the independent holdout tests one frozen candidate.</p>
<form id="experiment">
  <label>Candidates <input name="candidates" type="number" min="1" max="500" value="100" required></label>
  <label>Correlation <input name="correlation" type="number" min="0" max="1" step="0.05" value="0" required></label>
  <label>Seed <input name="seed" type="number" min="0" max="4294967295" value="42" required></label>
  <button type="submit">Run 1,000 trials</button>
</form>
<p id="experiment-result" role="status">Predict both rates before running the experiment.</p>
<noscript><p>Use the Python command below to run this experiment.</p></noscript>
</section>"""


def read_teaching(path):
    records = {}
    for line_number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        key, *fields = row.split("|")
        if len(fields) != 4 or not all(fields) or key in records:
            raise ValueError(f"{path}:{line_number}: invalid teaching record for {key}")
        records[key] = tuple(escape(value) for value in fields)
    return records


def render_part(rows, teaching):
    parts_html = []
    sidebar = []
    lesson_number = 0
    used = set()
    chapter_open = False
    module_open = False
    for kind, fields, module, chapter in rows[1:]:
        safe = [escape(value) for value in fields]
        if kind in ("module", "chapter", "lab") and chapter_open:
            parts_html.append("</section>")
            chapter_open = False
        if kind == "module":
            if module_open:
                parts_html.append("</section>")
            number, title = safe
            title = f"{number}. {title}" if number != "0" else title
            parts_html.append(f'<section class="module" id="module-{number}"><h2>{title}</h2>')
            sidebar.append(f'<a class="module-link" href="#module-{number}">{title}</a>')
            module_open = True
        elif kind == "chapter":
            number, title = safe
            chapter_id = number.lower().replace(".", "-")
            parts_html.append(f'<section class="chapter" id="chapter-{chapter_id}"><h3>{number} {title}</h3>')
            sidebar.append(f'<a class="chapter-link" href="#chapter-{chapter_id}">{number} {title}</a>')
            chapter_open = True
            lesson_number = 0
        elif kind == "lesson":
            title, explanation, example, task, answer = safe
            lesson_number += 1
            anchor = f"lesson-{chapter.lower().replace('.', '-')}-{lesson_number}"
            key = f"{chapter}.{lesson_number}"
            derivation, interpretation, problem, solution = teaching[key]
            used.add(key)
            parts_html.append(f"""
<article class="lesson" id="{anchor}">
<h4>{title}</h4>
<p>{explanation}</p>
<p>{derivation}</p>
<div class="worked-example">
<p><strong>Worked example.</strong> {example}</p>
<p>{interpretation}</p>
</div>
<p><strong>Quick check.</strong> {task}</p>
<details><summary>See the answer</summary><p>{answer}</p></details>
<p><strong>Independent practice.</strong> {problem}</p>
<details><summary>See the worked solution</summary><p>{solution}</p></details>
</article>""")
        elif kind == "lab":
            title, task = safe
            key = f"lab-{module}"
            setup, investigation, submission, checks = teaching[key]
            example_file = ROOT / "course" / "walkthroughs" / f"{int(module):02}.py"
            walkthrough = escape(example_file.read_text(encoding="utf-8"))
            used.add(key)
            bonus = ""
            if module == "3":
                bonus = DEMO
            if module == "10":
                bonus = (
                    '<p><a href="labs/protocol.txt" download>Download the research protocol</a></p>'
                    '<p>For the reserved evaluation, supply your assigned seed and save the raw data.</p>'
                    '<pre><code>python3 run.py 10 --phase holdout --seed RESERVED_SEED --csv paired.csv</code></pre>'
                    '<p>Replace <code>RESERVED_SEED</code> with the integer assigned for your study.</p>'
                )
            parts_html.append(f"""
<section class="lab" aria-labelledby="lab-{module}">
<h3 id="lab-{module}">Lab · {title}</h3>
<p>{task}</p>
{bonus}
<p>Unzip the <a href="quant-research-labs.zip" download>Python lab pack</a>, open a terminal in the extracted directory, and run:</p>
<pre><code>python3 run.py {module}</code></pre>
<details class="code-walkthrough">
<summary>Study a worked investigation in Python</summary>
<p>Read the comments and predict the output. Run <code>python3 example-{int(module):02}.py</code> from the unpacked lab directory.</p>
<pre><code>{walkthrough}</code></pre>
</details>
<ol class="lab-steps">
<li><strong>Establish a baseline.</strong> {setup}</li>
<li><strong>Run a controlled investigation.</strong> {investigation}</li>
<li><strong>Submit your evidence.</strong> {submission}</li>
</ol>
<details><summary>Checks and interpretation</summary><p>{checks}</p></details>
</section>""")
    if chapter_open:
        parts_html.append("</section>")
    if module_open:
        parts_html.append("</section>")
    if unused := teaching.keys() - used:
        raise ValueError(f"Teaching records do not match lesson or lab IDs: {sorted(unused)}")
    return "".join(parts_html), '<nav class="sidebar" aria-label="Modules in this part">' + "".join(sidebar) + "</nav>"


def build():
    modules = {}
    parts = []
    for path in sorted((ROOT / "course").glob("*.txt")):
        rows = read_part(path)
        label, title, _ = rows[0][1]
        parts.append((path.stem, label, title))
        modules[path.stem] = rows
    core = [row for slug, rows in modules.items() if slug != "00-primer" for row in rows]
    expected = {"part": 4, "module": 10, "chapter": 20, "lesson": 60, "lab": 10}
    counts = {kind: sum(row[0] == kind for row in core) for kind in expected}
    if counts != expected:
        raise ValueError(f"Incomplete core curriculum: {counts}")

    pages = {}
    cards = []
    for slug, label, title in parts:
        rows = modules[slug]
        _, _, subtitle = rows[0][1]
        teaching = read_teaching(ROOT / "course" / "teaching" / f"{slug}.txt")
        content, sidebar = render_part(rows, teaching)
        pages[f"{slug}.html"] = render_page(title, title, subtitle, slug, parts, content, sidebar,
                                           demo=slug == "01-foundations")
        cards.append(f'<li><p>{escape(label)}</p><h3><a href="{slug}.html">{escape(title)}</a></h3>'
                     f'<p>{escape(subtitle)}</p></li>')
    index = f"""<section class="start" aria-labelledby="start-title">
<h2 id="start-title">Start here</h2>
<p>Take the primer if you need a refresh on Python and algebra. In each lesson, follow the derivation, work the example, then tackle the independent problem before opening the solution. Each module closes with a guided Python investigation and a submission brief.</p>
<p>The four parts span 10 modules, 20 chapters and 60 core lessons. Use the 12-week sequence as a suggested pace. Set aside time for exercises, code changes and writing up each investigation.</p>
<p><a class="primary" href="01-foundations.html">Start Part I</a>
<a href="quant-research-labs.zip" download>Download the Python labs</a></p>
<p>Use Python 3.10 or later. The scripts use the standard library and generate their own synthetic data.</p>
</section>
<section aria-labelledby="parts-title"><h2 id="parts-title">Course parts</h2><ul class="cards">{"".join(cards)}</ul></section>
"""
    pages["index.html"] = render_page(
        "Course overview", "Quant Research Lab",
        "Learn quantitative finance and systematic trading research through worked maths and reproducible Python labs.",
        "index", parts, index
    )
    return pages


def build_pack():
    """Produce a deterministic archive so published downloads can be checked."""
    import io

    archive = io.BytesIO()
    with ZipFile(archive, "w") as pack:
        for path in sorted((DOCS / "labs").iterdir()):
            if path.suffix in (".py", ".txt"):
                pack.writestr(ZipInfo(path.name), path.read_bytes(), compress_type=ZIP_DEFLATED)
        for path in sorted((ROOT / "course" / "walkthroughs").glob("*.py")):
            pack.writestr(ZipInfo(f"example-{path.name}"), path.read_bytes(), compress_type=ZIP_DEFLATED)
    return archive.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check tracked Pages output")
    args = parser.parse_args()
    files = {name: body.encode("utf-8") for name, body in build().items()}
    files["quant-research-labs.zip"] = build_pack()
    for name, contents in files.items():
        path = DOCS / name
        if args.check:
            if not path.is_file() or path.read_bytes() != contents:
                raise SystemExit(f"{path}: stale output; run python3 scripts/build_course.py")
        else:
            path.write_bytes(contents)


if __name__ == "__main__":
    main()
