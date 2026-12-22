"""Check v3 project sources, resume, layout and HTML using Python's standard library."""

import re
import sys
from html.parser import HTMLParser
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def field(text, key):
    match = re.search(rf"^{re.escape(key)} (.+)$", text, re.M)
    return match[1].strip() if match else ""


class Portfolio(HTMLParser):
    """Collect visible headings and metadata in document order, per sheet."""

    def __init__(self):
        super().__init__()
        self.pages = []
        self.capture = None
        self.shared = False
        self.job_heading = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if "sheet" in classes:
            self.pages.append({"resume": "resume" in classes, "items": [], "labels": []})
        if not self.pages:
            return
        page = self.pages[-1]
        if "project-header" in classes:
            self.shared = True
        if "company-project-heading" in classes:
            self.job_heading = True
        if "page-number" in classes:
            page["labels"].append(attrs.get("aria-label"))
            kind = "page"
        elif page["resume"]:
            if tag == "h4":
                kind = "name"
            elif self.job_heading and "date" in classes:
                kind = "date"
            else:
                return
        elif "project-name" in classes or (self.shared and tag == "h2"):
            kind = "name"
        elif "case-title" in classes:
            kind = "case"
        elif "meta" in classes:
            kind = "meta"
        else:
            return
        self.capture = (tag, kind, [])

    def handle_data(self, data):
        if self.capture:
            self.capture[2].append(data)

    def handle_endtag(self, tag):
        if tag == "div":
            self.job_heading = False
        if tag == "header":
            self.shared = False
        if self.capture and self.capture[0] == tag:
            _, kind, parts = self.capture
            value = " ".join("".join(parts).split())
            self.pages[-1]["items"].append((kind, value))
            self.capture = None


def check(root=ROOT):
    folder = root / "content/v3"
    layout = (folder / "layout.md").read_text(encoding="utf-8")
    resume = (folder / "resume.md").read_text(encoding="utf-8")
    html = Portfolio()
    html.feed((root / "index-v3.html").read_text(encoding="utf-8"))
    html.close()
    errors = []

    def compare(label, expected, actual):
        if expected != actual:
            errors.append(f"{label} | 기준 {expected!r} | 확인 {actual!r}")

    files = sorted(folder.glob("[0-9]*-*.md"))
    if not files:
        errors.append("개별 프로젝트 원고 없음")
    toc, jobs, cases = [], [], []
    shared = None
    for i, path in enumerate(files, 1):
        text = path.read_text(encoding="utf-8")
        name, title = field(text, "#"), field(text, "##")
        period, role = field(text, "- 기간:"), field(text, "- 역할:")
        personal = field(text, "- 구분:") == "개인 프로젝트"
        if not (name and title and role and (personal or period)):
            errors.append(f"{path.name} 제목, 기간 또는 역할 누락")
        toc.append((str(i), title, path.name))
        # FireWatcher has one shared header and two separately titled cases.
        if path.name == "05-avro.md":
            compare(path.name, shared, (period, role))
            cases.append(("case", title))
            continue
        if not personal:
            jobs.append((name, period))
        cases.append(("name", name))
        if path.name == "04-cctv-recovery.md":
            shared = period, role
        else:
            cases.append(("case", title))
        if period:
            cases.append(("date", period))
        cases.append(("role", role))
        if path.name == "04-cctv-recovery.md":
            cases.append(("case", title))

    compare("layout.md 목차", toc, re.findall(r"^(\d+)\. \[([^\]]+)\]\(([^)]+)\)", layout, re.M))
    sections = re.split(r"^## ", resume, flags=re.M)[1:]
    md_jobs = []
    for number, section in enumerate(sections, 1):
        for block in re.split(r"^#### ", section, flags=re.M)[1:]:
            md_jobs.append((number, block.splitlines()[0].strip(), field(block, "기간:")))
    for i, (source, summary) in enumerate(zip_longest(jobs, md_jobs), 1):
        compare(f"resume.md 프로젝트 {i}", source, summary[1:] if summary else None)

    rows = re.findall(r"^\|\s*(\d+)\s*\|", layout, re.M)
    compare("layout.md 쪽 번호", [str(i+1) for i in range(len(html.pages))], rows)
    compare("layout.md 분량", f"이력서 {len(sections)}쪽, 경력기술서 {len(rows)-len(sections)}쪽",
            field(layout, "- 분량:"))
    actual_cases = []
    for i, page in enumerate(html.pages, 1):
        items = page["items"]
        compare(f"HTML {i}쪽 번호", [str(i)], [v for k, v in items if k == "page"])
        compare(f"HTML {i}쪽 접근성 표기", [f"{i}쪽"], page["labels"])
        compare(f"HTML {i}쪽 이력서 여부", i <= len(sections), page["resume"])
        if page["resume"]:
            expected = [(k, v) for n, name, date in md_jobs if n == i
                        for k, v in (("name", name), ("date", date))]
            compare(f"HTML {i}쪽 프로젝트", expected, [(k, v) for k, v in items if k != "page"])
            continue
        for kind, value in items:
            if kind == "meta":
                for part in value.split(" / "):
                    key, _, data = part.partition(" ")
                    if key in ("기간", "역할"):
                        actual_cases.append(("date" if key == "기간" else "role", data))
            elif kind != "page":
                actual_cases.append((kind, value))
    for i, pair in enumerate(zip_longest(cases, actual_cases), 1):
        compare(f"HTML 경력기술서 항목 {i}", *pair)
    return errors


if __name__ == "__main__":
    failures = check()
    for failure in failures:
        print(failure, file=sys.stderr)
    if failures:
        sys.exit(1)
    print("v3 프로젝트명, 기간, 경력기술서 역할, 사례 목차, 쪽 번호 검사 통과")
