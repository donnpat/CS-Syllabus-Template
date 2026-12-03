#!/usr/bin/env python3
"""Build outcomes/<course>.tex and outcomes/courses.json from the EECS ABET "Core Syllabus" exports.

    python3 outcomes/make_outcomes.py outcomes/source/CS-Courses-ABET.zip   (Patrick's export, kept out of git)

The exports are Word files (.doc names, .docx contents, behind some stray PHP warnings) from the ABET Course Data
Collection Tool (eecs.engineering.oregonstate.edu/education/abet, ONID login). Each gives the course title, catalog
description, credits, prerequisites and the Course Learning Outcomes ("CLO 3: ... (1, 6)", where the numbers are
ABET student outcomes). Wording is kept verbatim; only LaTeX special characters are escaped.
"""
import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def paragraphs(docx_bytes):
    i = docx_bytes.find(b"PK\x03\x04")
    x = zipfile.ZipFile(io.BytesIO(docx_bytes[i:])).read("word/document.xml").decode()
    return [html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))).strip()
            for p in re.findall(r"<w:p[ >].*?</w:p>", x, re.S)]


def tex(s):
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}"), ("’", "'"), ("“", "``"), ("”", "''")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def field(ps, label):
    for p in ps:
        if p.startswith(label + ":"):
            return p.split(":", 1)[1].strip()
    return ""


def main(src):
    out = {}
    z = zipfile.ZipFile(src)
    for name in sorted(z.namelist()):
        m = re.match(r"([A-Z]+)(\d+)_oncampus_(\d{4}-\d\d-\d\d)", Path(name).name)
        if not m:
            continue
        ps = [p for p in paragraphs(z.read(name)) if p]
        code = f"{m.group(1)} {m.group(2)}"
        title = re.sub(r"\s*Core Syllabus\s*$", "", ps[0]).split(" - ", 1)[-1].strip()
        clos = []
        for p in ps:
            c = re.match(r"CLO\s*(\d+):\s*(.*)", p)
            if c:
                text, tags = c.group(2).strip(), ""
                t = re.search(r"\s*\(([\d,\s]+)\)\s*\.?\s*$", text)
                if t:
                    text, tags = text[:t.start()].rstrip(), ", ".join(dict.fromkeys(  # "(4, 4, 5)" -> "4, 5"
                        x.strip() for x in t.group(1).split(",") if x.strip()))
                clos.append({"text": text, "abet": tags})
        key = (m.group(1) + m.group(2)).lower()
        out[key] = {"code": code, "title": title, "catalog": field(ps, "Catalog Description"),
                    "credits": field(ps, "Credits"), "prerequisites": field(ps, "Prerequisites"),
                    "source_date": m.group(3), "outcomes": clos}
        lines = [f"%% {code}: {title}. Course Learning Outcomes from the EECS ABET core syllabus ({m.group(3)}),",
                 "%% verbatim; \\abet{...} = ABET student outcomes. Regenerate with outcomes/make_outcomes.py."]
        lines += [f"\\item {tex(c['text'])}" + (f"\\abet{{{c['abet']}}}" if c["abet"] else "") for c in clos]
        (HERE / f"{key}.tex").write_text("\n".join(lines) + "\n")
    (HERE / "courses.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    empty = [k for k, v in out.items() if not v["outcomes"]]
    print(f"{len(out)} courses; {sum(len(v['outcomes']) for v in out.values())} outcomes"
          + (f"; no CLOs found: {', '.join(empty)}" if empty else ""))


if __name__ == "__main__":
    main(sys.argv[1])
