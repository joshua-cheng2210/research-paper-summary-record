"""One-time migration: relevant paper summary.docx -> papers.json (structured)."""
import json, re, sys, os
from docx import Document

SRC = sys.argv[1] if len(sys.argv) > 1 else "relevant paper summary.docx"
OUT = sys.argv[2] if len(sys.argv) > 2 else "papers.json"

# label in col1 -> json field
LABELMAP = {
    "type": "type", "author": "authors", "authors": "authors",
    "title": "title", "journal": "journal", "year": "year",
    "volume": "volume", "issue": "issue", "pages": "pages",
    "doi": "doi", "file": "file", "url": "url", "link": "url",
    "edition": "edition", "city": "city", "publisher": "publisher",
    "isbn": "isbn", "series": "series",
    "chapter title": "chapter_title", "book title": "book_title",
    "editors": "editors", "editor": "editors",
}
# canonical empty record
def blank():
    return {
        "id": None, "type": "", "authors": [], "title": "",
        "journal": "", "year": "", "volume": "", "issue": "", "pages": "",
        "doi": "", "file": "", "url": "", "edition": "", "city": "",
        "publisher": "", "isbn": "", "series": "", "chapter_title": "",
        "book_title": "", "editors": "",
        "what_they_did": "", "key_findings": "", "relevance": "", "keywords": [],
    }

def parse_col1(text):
    rec = blank()
    for line in text.split("\n"):
        line = line.strip()
        if not line or ": " not in line:
            continue
        label, _, value = line.partition(": ")
        key = LABELMAP.get(label.strip().lower())
        if not key:
            continue
        value = value.strip()
        if key == "authors":
            rec[key] = [a.strip() for a in value.split(";") if a.strip()]
        elif key == "year":
            m = re.search(r"\d{4}", value)
            rec[key] = int(m.group()) if m else value
        else:
            rec[key] = value
    return rec

doc = Document(SRC)
t = doc.tables[0]
papers = []
for ri, row in enumerate(t.rows):
    if ri == 0:
        continue
    cells = [c.text.strip() for c in row.cells]
    rec = parse_col1(cells[0])
    rec["id"] = ri
    rec["what_they_did"] = cells[1]
    rec["key_findings"] = cells[2]
    rec["relevance"] = cells[3]
    rec["keywords"] = [k.strip() for k in cells[4].split(";") if k.strip()]
    papers.append(rec)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(papers, f, indent=2, ensure_ascii=False)
print(f"Wrote {len(papers)} papers to {OUT}")
