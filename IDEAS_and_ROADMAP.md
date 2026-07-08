# Literature Summary — Ideas & Roadmap

A living scratchpad for future development. Add ideas freely; nothing here is committed.
Tags: **[Easy]** low effort · **[Medium]** some craft · **[Hard]** genuinely difficult / be skeptical.
Value: **[High]** / **[Med]** / **[Low]** relative to the research workflow.

**Last updated: 2026-07-08.**

---

## Framing

Building this for myself means I'm the user, the domain expert, and the QA all at once — a very tight feedback loop. Prioritize the high-value, low-effort wins first; be skeptical of the flashy-but-hard ones.

Three big capabilities, in increasing order of difficulty:

1. Semantic library — embed papers, search by meaning, chat with them (RAG). Solved problem. **Easy-ish.**
2. Relationship graph — cluster/link papers by topic, citation, relevance-to-my-work. **Doable, some craft.**
3. Research gap detection — find what's missing in the literature. **Genuinely hard. Be skeptical.**

---

## 1. Semantic search + chat (RAG)  — [Easy] [High value]

The mature, worth-building-first piece.

- **Embed each paper**: chunk it, run through an embedding model → vectors in a local vector DB (Chroma / LanceDB). Runs locally.
- **Search by meaning**: query in natural language ("papers about X that use method Y"); cosine similarity retrieves by meaning, not keyword overlap. Directly fixes the keyword-search limitation.
- **RAG chat on top**: summarize, ask questions across the whole library ("which papers touched on Z?").
- **The real differentiator — personal relevance**: add a personal notes/annotations layer that also gets embedded, then score relevance against *my research-interest vector*, not a generic one. This is what existing tools don't do.
- **"Remember what I've read"**: track read state + my notes; retrieval weighted by what I've actually engaged with.

> Prototype-able in a weekend against the existing `processed papers/` folder.

## 2. Relationship graph  — [Medium] [Med–High value]

Three edge types, toggleable in one visualization:

- **Topic links**: cluster embedding vectors (UMAP → 2D + HDBSCAN, or k-means). Nearby papers = related → the visual map.
- **Citation links**: pull real citation edges from **Semantic Scholar** or **OpenAlex** APIs (both free).
- **Relevance-to-my-work links**: manual + LLM-assisted. I write what my research is about; the LLM scores/explains each paper's connection.

## 3. Research gap detection  — [Hard] — read this carefully

Push-back: "plot papers as vectors, find empty regions = gaps" is intuitive but mostly **wrong**.

- Empty space in embedding space ≠ a real gap. Most empty regions are empty because the combination is nonsensical, disproven, or not a coherent question. Geometry can't tell "unexplored" from "impossible/useless."
- Real gaps are **stated in the text**, not implied by geometry. Papers literally write "future work should…", "a limitation is…", "no prior work has…". Mining those sentences is far more reliable than vector voids.
- Bulk downloading hits legal/access walls fast (paywalls, publisher terms). Realistic supply = open-access corpora: **arXiv, OpenAlex, PubMed Central, Semantic Scholar dataset.**

**A defensible version:**

1. Extract "future work / limitations / open questions" sections from every paper via LLM.
2. Cluster and aggregate them. A gap flagged independently by ~15 papers is a real signal.
3. Cross-reference the citation graph: has anything published *since* addressed it? Unaddressed + frequently-cited = a genuine opportunity.

## 4. Smart read feature  — [Medium] [High value]

Reduce the "read it three times" problem (skim → real read → deep questioning).

- **Hypothesis highlighting**: auto-detect and highlight the hypothesis/aim so it's findable at a glance while skimming.
- **Paragraph-level summaries**: a one-line gist per paragraph, so skimming and re-reading collapse into one pass. Expand to full text on demand.
- (Possible extensions: highlight methods, key results, and limitations in distinct colors; a "layers" toggle — skim layer / detail layer / deep layer.)

---

## Backlog / smaller ideas (from build sessions)

- **`fully_processed` UI**: badge + filter for rows still at `0`; a progress counter per tab.
- **Scheduled auto-processing**: a scheduled task that fills `fully_processed: 0` papers (with PDFs) N-per-run on a cadence — bounded to control token cost.
- **BibTeX / Zotero export**: near-free given the structured JSON; export a `.bib` from the citation fields.
- **Validation flags**: warn on missing DOI, bad `relevance` format, <5 keywords.
- **Claude-API auto-summaries** (optional, needs own key): fully hands-off filling of analytical fields.
- **Compact Word export option** alongside the full per-type tables.
- **"Fit to window" / reset column widths** button for wide tabs.
- **Separate "added" vs "processed" dates** if they ever diverge.

## Guardrails / lessons

- Keep `papers.json` the single master; the docx stays a disposable export.
- OneDrive can truncate mid-write — rely on `backups/` and validate JSON after writes.
- Prefer text-stated evidence over geometric inference (see §3).
- Watch token cost on any LLM-in-the-loop feature; make batch size a knob.

## smaller things to work on as well
- in dark mode, make the table border lines brighter or thicker or more visible. itskinda hard to see at the moment.
- i dont think the search function works across all the tabs right now. it only search on the tab im currently on
- i think the "review / meta-analysis" tab should have the same column and processing as the research article tab except the hypothesis
- have a go back up to the top of the page button 
- for the "further questions" column, it is numbered index, but each new number should start on a new line