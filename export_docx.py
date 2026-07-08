"""Generate 'relevant paper summary.docx' from papers.json.
One landscape table per paper category (Research, Review, Book), each with its
own columns. JSON is the master; this docx is a disposable export."""
import json, sys, time
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.section import WD_ORIENT

JSON_PATH = sys.argv[1] if len(sys.argv) > 1 else "papers.json"
OUT_PATH  = sys.argv[2] if len(sys.argv) > 2 else "relevant paper summary.docx"

# citation labeled-field order per paper type (column 1 content)
JOURNAL = [("Type","type"),("Author","authors"),("Title","title"),("Journal","journal"),
           ("Year","year"),("Volume","volume"),("Issue","issue"),("Pages","pages"),
           ("DOI","doi"),("File","file"),("Keywords","keywords"),("Processed","date_added")]
BOOK = [("Type","type"),("Author","authors"),("Title","title"),("Series","series"),
        ("Edition","edition"),("Year","year"),("City","city"),("Publisher","publisher"),
        ("ISBN","isbn"),("DOI","doi"),("URL","url"),("File","file"),
        ("Keywords","keywords"),("Processed","date_added")]
CHAPTER = [("Type","type"),("Author","authors"),("Chapter title","chapter_title"),
           ("Book title","book_title"),("Editors","editors"),("Year","year"),
           ("Pages","pages"),("Publisher","publisher"),("DOI","doi"),("File","file"),
           ("Keywords","keywords"),("Processed","date_added")]

def cite_order(p):
    t=(p.get("type") or "").lower()
    if "chapter" in t: return CHAPTER
    if "book" in t:    return BOOK
    return JOURNAL

# category -> (heading, [(column label, field)])  (Citation column is implicit first)
CATEGORIES = [
  ("research","Research Articles",
    [("Summary","what_they_did"),("Purpose","purpose"),("Hypothesis","hypothesis"),
     ("Method details","method_details"),("Key findings","key_findings"),
     ("Discussion & limitations","discussion_limitations"),
     ("Relevance","relevance"),("Further questions","further_questions")]),
  ("review","Reviews / Meta-analyses",
    [("Scope","what_they_did"),("Key conclusions","key_findings"),
     ("Relevance","relevance"),("Further questions","further_questions")]),
  ("book","Books & Book Chapters",
    [("Summary","what_they_did"),("Key points","key_findings"),("Relevance","relevance")]),
]

def category(p):
    t=(p.get("type") or "").lower()
    if "book" in t: return "book"
    if "review" in t or "meta" in t or "guideline" in t: return "review"
    return "research"

def fmt(field,p):
    v=p.get(field,"")
    if field in ("authors","keywords"):
        return "; ".join(v) if isinstance(v,list) else str(v)
    return str(v)

def add_cite_cell(cell,p):
    first=True
    for label,field in cite_order(p):
        val=fmt(field,p)
        if not val and label!="Type": continue
        para=cell.paragraphs[0] if first else cell.add_paragraph()
        first=False
        rl=para.add_run(label+": "); rl.bold=True; rl.font.size=Pt(8)
        rv=para.add_run(val); rv.font.size=Pt(8)

def build_table(doc,heading,cols,rows):
    doc.add_heading(heading,level=1)
    ncol=len(cols)+1
    table=doc.add_table(rows=1,cols=ncol); table.style="Table Grid"
    hdr=table.rows[0].cells
    r=hdr[0].paragraphs[0].add_run("Full Citation"); r.bold=True
    for i,(label,field) in enumerate(cols,start=1):
        r=hdr[i].paragraphs[0].add_run(label); r.bold=True
    for p in rows:
        cells=table.add_row().cells
        add_cite_cell(cells[0],p)
        for i,(label,field) in enumerate(cols,start=1):
            cells[i].text=fmt(field,p)
    doc.add_paragraph("")

def save_with_retry(doc,path,attempts=12):
    last=None
    for _ in range(attempts):
        try: doc.save(path); return
        except PermissionError as e: last=e; time.sleep(3)
    raise last

def main():
    papers=json.load(open(JSON_PATH,encoding="utf-8"))
    doc=Document()
    sec=doc.sections[0]
    sec.orientation=WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for m in ("left_margin","right_margin","top_margin","bottom_margin"):
        setattr(sec,m,Inches(0.5))
    doc.add_heading("Literature Summary",level=0)
    total=0
    for cat_id,heading,cols in CATEGORIES:
        rows=[p for p in papers if category(p)==cat_id]
        if not rows: continue
        rows.sort(key=lambda p:p.get("id",0))
        build_table(doc,f"{heading} ({len(rows)})",cols,rows)
        total+=len(rows)
    save_with_retry(doc,OUT_PATH)
    print(f"Generated {OUT_PATH}: {total} papers across per-type tables")

if __name__=="__main__":
    main()
