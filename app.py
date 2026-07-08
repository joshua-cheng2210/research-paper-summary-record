"""Local web app for the literature summary. JSON is the master data store.
Run:  python app.py   then open http://localhost:5000
"""
import json, os, re, shutil, sys, datetime, subprocess
from flask import Flask, request, jsonify, render_template

BASE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE, "papers.json")
PROCESSED = os.path.join(BASE, "processed papers")
BACKUP_DIR = os.path.join(BASE, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(PROCESSED, exist_ok=True)

app = Flask(__name__, template_folder=os.path.join(BASE, "templates"))

# ---------- data helpers ----------
def load_papers():
    if not os.path.exists(JSON_PATH):
        return []
    with open(JSON_PATH, encoding="utf-8") as f:
        return json.load(f)

def save_papers(papers):
    # timestamped backup
    if os.path.exists(JSON_PATH):
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(JSON_PATH, os.path.join(BACKUP_DIR, f"papers.{ts}.json"))
    # atomic write: temp then replace
    tmp = JSON_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(papers, f, indent=2, ensure_ascii=False)
    os.replace(tmp, JSON_PATH)

def next_id(papers):
    return (max([p.get("id", 0) for p in papers], default=0) or 0) + 1

# ---------- routes ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/papers", methods=["GET"])
def get_papers():
    return jsonify(load_papers())

@app.route("/api/papers", methods=["POST"])
def post_papers():
    papers = request.get_json(force=True, silent=True)
    if papers is None:
        try:
            papers = json.loads(request.data.decode("utf-8"))
        except Exception as e:
            return jsonify({"ok": False, "error": f"bad JSON: {e}"}), 400
    save_papers(papers)
    return jsonify({"ok": True, "count": len(papers)})

@app.route("/api/generate", methods=["POST"])
def generate_docx():
    try:
        out = os.path.join(BASE, "relevant paper summary.docx")
        r = subprocess.run([sys.executable, os.path.join(BASE, "export_docx.py"),
                            JSON_PATH, out], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return jsonify({"ok": False, "error": r.stderr or r.stdout}), 500
        return jsonify({"ok": True, "message": r.stdout.strip()})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/api/open_pdf", methods=["POST"])
def open_pdf():
    fname = (request.get_json(force=True) or {}).get("file", "")
    path = os.path.join(PROCESSED, fname)
    if not fname or not os.path.exists(path):
        return jsonify({"ok": False, "error": f"Not found: {fname}"}), 404
    try:
        if os.name == "nt":
            os.startfile(path)              # Windows
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# ---------- process new PDFs ----------
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")

def initials(given):
    parts = re.split(r"[\s]+", given.strip())
    out = []
    for part in parts:
        sub = part.split("-")
        out.append("-".join(s[0].upper() + "." for s in sub if s))
    return " ".join(out)

def apa_authors(cr_authors):
    res = []
    for a in cr_authors or []:
        fam = a.get("family", "").strip()
        giv = a.get("given", "").strip()
        res.append(f"{fam}, {initials(giv)}" if giv else fam)
    return res

def crossref(doi):
    import requests
    r = requests.get(f"https://api.crossref.org/works/{doi}",
                     headers={"User-Agent": "LitSummary/1.0 (mailto:chengjoshua22@gmail.com)"},
                     timeout=20)
    r.raise_for_status()
    m = r.json()["message"]
    def yr(m):
        for k in ("published-print", "published-online", "issued"):
            if m.get(k, {}).get("date-parts"):
                return m[k]["date-parts"][0][0]
        return ""
    ct = (m.get("container-title") or [""])[0]
    return {
        "type": "Journal article",
        "authors": apa_authors(m.get("author")),
        "title": (m.get("title") or [""])[0],
        "journal": ct, "year": yr(m),
        "volume": m.get("volume", ""), "issue": m.get("issue", ""),
        "pages": m.get("page", ""), "doi": m.get("DOI", doi),
    }

def extract_doi(pdf_path):
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            for pg in pdf.pages[:3]:
                txt = pg.extract_text() or ""
                mo = DOI_RE.search(txt)
                if mo:
                    return mo.group().rstrip(".,;)")
    except Exception:
        pass
    return None

def short_title(title):
    words = re.sub(r"[^\w\s-]", "", title).split()
    return " ".join(words[:6])

def make_filename(authors, year, title):
    fams = [a.split(",")[0].strip() for a in authors] or ["Unknown"]
    if len(fams) == 1: tag = fams[0]
    elif len(fams) == 2: tag = f"{fams[0]} & {fams[1]}"
    else: tag = f"{fams[0]} et al"
    name = f"{tag} ({year}) {short_title(title)}.pdf"
    return re.sub(r'[\\/:*?"<>|]', "", name)

@app.route("/api/process", methods=["POST"])
def process_new():
    papers = load_papers()
    known_files = {p.get("file", "") for p in papers}
    added, skipped = [], []
    for fn in sorted(os.listdir(BASE)):
        if not fn.lower().endswith(".pdf"):
            continue
        src = os.path.join(BASE, fn)
        if not os.path.isfile(src):
            continue
        doi = extract_doi(src)
        rec = {"id": next_id(papers), "type": "Journal article", "authors": [],
               "title": "", "journal": "", "year": "", "volume": "", "issue": "",
               "pages": "", "doi": "", "file": "", "url": "", "edition": "",
               "city": "", "publisher": "", "isbn": "", "series": "",
               "chapter_title": "", "book_title": "", "editors": "",
               "what_they_did": "", "key_findings": "", "relevance": "",
               "keywords": [], "date_added": datetime.date.today().isoformat(),
               "fully_processed": 0,
               "needs_review": True}
        note = ""
        if doi:
            rec["doi"] = doi
            try:
                rec.update(crossref(doi))
            except Exception as e:
                note = "DOI found but auto-lookup failed here; open Edit and click Fetch. "
        if not rec["title"]:
            rec["title"] = os.path.splitext(fn)[0]
            note += "no metadata — fill manually"
        new_name = make_filename(rec["authors"], rec["year"] or "n.d.", rec["title"])
        dest = os.path.join(PROCESSED, new_name)
        if new_name in known_files or os.path.exists(dest):
            skipped.append(f"{fn} (already processed)")
            continue
        shutil.move(src, dest)
        rec["file"] = new_name
        papers.append(rec)
        added.append({"file": new_name, "note": note.strip(" ;")})
    if added:
        save_papers(papers)
    return jsonify({"ok": True, "added": added, "skipped": skipped})


@app.route("/api/fetch_doi", methods=["POST"])
def fetch_doi():
    doi = (request.get_json(force=True) or {}).get("doi", "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    if not doi:
        return jsonify({"ok": False, "error": "No DOI provided"}), 400
    try:
        return jsonify({"ok": True, "data": crossref(doi)})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    import webbrowser, threading
    threading.Timer(1.2, lambda: webbrowser.open("http://localhost:5000")).start()
    app.run(port=5000, debug=False)
