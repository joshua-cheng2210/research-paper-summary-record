# Scheduled-task prompt — auto-complete the Literature Summary DB

Paste the block below into the scheduler as the task's instructions.
Suggested schedule: **once every 3 days** (or daily if you want the backlog cleared faster).
Cost control: it processes **1 paper per run** and only runs while `auto_process.txt` allows it.

---

You are maintaining the Literature Summary database in
`C:\Users\Admin\Documents\work\UR-DPT\augFB paper\relevant papers\`.
Work carefully and touch as little as possible.

STEP 0 — Read `C:\Users\Admin\Documents\work\UR-DPT\augFB paper\CLAUDE.md` for the schema,
the type→tab mapping, field definitions, and conventions. The master file is `papers.json`.

STEP 1 — BUDGET / OFF-SWITCH. Read `auto_process.txt` in the relevant-papers folder.
- If it is missing, empty, `0`, or `off`: STOP now. Do nothing else. (This is the budget guard.)
- Otherwise it is a number = how many papers may still be processed. Continue.

STEP 2 — Pick ONE paper to process:
- Candidates = papers in `papers.json` with `fully_processed` == 0 that have a non-empty `file`
  which exists in `processed papers/`.
- Order: highest `relevance` first (parse the leading X in "X/5"; empty relevance goes last), then by `id`.
- If there are no candidates, STOP and report "nothing left to process".
- Take the FIRST candidate only (process exactly 1 paper this run).

STEP 3 — Read that paper's PDF and fill the fields required for its tab (see CLAUDE.md):
- Research article: `what_they_did` (Summary), `purpose`, `hypothesis`, `method_details`,
  `key_findings`, `discussion_limitations`, `relevance`, `further_questions`, `keywords`.
- Review / meta-analysis: `what_they_did` (Scope), `key_findings` (Key conclusions),
  `relevance`, `further_questions`, `keywords`.
Rules:
- `relevance` format: `X/5 — short reason` tied to Josh's study.
- `keywords`: 5–8 items, array.
- `further_questions`: 3–4 numbered questions linking the paper to Josh's research (below).
- Keep existing non-empty fields unless clearly wrong. If a field truly doesn't apply
  (e.g., no stated hypothesis), write "Not stated". Leave empirical-only fields blank for reviews.
- Set `fully_processed` = 1 for that paper.

STEP 4 — SAVE SAFELY:
- First copy `papers.json` to `backups/papers.<YYYYMMDD-HHMMSS>.json`.
- Write via a temp file then replace (atomic). Re-read and confirm it is valid JSON and the
  paper COUNT is unchanged. Do NOT modify any other row. Do NOT regenerate the Word doc.

STEP 5 — Update the budget and report:
- Decrement the number in `auto_process.txt` by 1 (min 0).
- Report: which paper you completed, and how many papers still have `fully_processed` == 0.

JOSH'S RESEARCH CONTEXT (for `relevance` and `further_questions`):
A study on concurrent augmented feedback (visual vs. auditory) during a cognitively demanding
dual-task reaching task on the Kinereach system — examining cognitive load, movement time and
trajectory, and dominant vs. non-dominant hand. Builds on Jayasinghe (2024). Themes:
augmented feedback, external focus of attention, task-relevant dimensions, cognitive-motor
interference / dual-task cost, motor learning and the guidance effect.

---

## How to use the budget (`auto_process.txt`)
- Contains a single number. `0` = paused (task does nothing).
- Set it to e.g. `5` to let the task complete the next 5 papers (one per run); it counts down to 0.
- Edit it any time to top up or pause. Deleting the file also pauses the task.
