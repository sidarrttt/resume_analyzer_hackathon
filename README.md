# Resume Analyzer

A fully rule-based resume analysis tool built in Python, with a standalone web frontend.
**No AI, no API key required — everything runs locally.**

## Project Structure

```
resume_project/
│
├── constants.py           # All project-wide constants & config
├── extractor.py           # File reading — PDF & DOCX (OOP + inheritance)
├── analyzer.py            # Core logic — keyword matching, scoring, tips
├── models.py              # AnalysisResult dataclass
├── logger.py              # File I/O — saves results to analysis_log.txt
├── resume_analyzer.py     # Orchestrator (facade) — used by the UI
├── app.py                 # Tkinter desktop GUI
├── resume_analyzer.html   # Standalone web frontend (open in any browser)
└── requirements.txt
```

## Python Concepts Used

| Concept | Where |
|---|---|
| OOP — Classes | All modules |
| Inheritance | `extractor.py` — PDFExtractor, DOCXExtractor extend BaseExtractor |
| Encapsulation | Private methods (`_read`, `_clean`) throughout |
| Abstract Classes | `BaseExtractor` in `extractor.py` |
| Modules & Packages | 6 separate modules, all imported cleanly |
| Data Structures | `set` (keyword matching), `dict` (sections), `list` (results) |
| File Handling | `logger.py` — append, read, write modes |
| Exception Handling | Custom exceptions in `extractor.py`, try/except throughout |
| Dataclass | `AnalysisResult` in `models.py` |
| Factory Pattern | `get_extractor()` in `extractor.py` |
| Type Hints | Used throughout all modules |

## Setup — Desktop App (Tkinter)

```bash
pip install -r requirements.txt
python app.py
```

## Setup — Web Frontend

Just open `resume_analyzer.html` in any browser — no installation needed.

**Features:**
- Upload PDF (text extracted via pdf.js in-browser), DOCX, or TXT resume
- Or paste resume text directly
- Paste job description
- Instant keyword match score with animated ring indicator
- Matched / missing keyword pills
- Personalised suggestion paragraphs
- ATS tips based on detected resume sections
- Analysis history saved in browser localStorage

## How It Works

1. User uploads a PDF or DOCX resume (desktop) or uploads/pastes text (web)
2. `extractor.py` reads and extracts text (desktop only; web uses pdf.js for PDFs)
3. `analyzer.py` detects sections, extracts keywords, calculates score
4. `logger.py` saves results to `analysis_log.txt` (desktop only)
5. UI displays score, matched/missing keywords, suggestions, ATS tips

## Bug Fixes Applied

- **`resume_analyzer.py`**: Moved `import os` to module top-level (was inside method)
- **`extractor.py`**: Fixed `DOCXExtractor` duplicate line bug — table cells that appear in paragraphs are now deduplicated
- **`logger.py`**: Fixed missing trailing newline in log file output
- **`app.py`**: Added `import os`, replaced manual path splitting with `os.path.basename()` for cross-platform compatibility
- **`resume_analyzer.html`**: Fixed `history` variable name collision with `window.history` (renamed to `analysisHistory`)
- **`resume_analyzer.html`**: Fixed PDF upload — now extracts real text using pdf.js instead of a placeholder string
- **`resume_analyzer.html`**: Fixed DOCX upload — extracts text from `<w:t>` XML tags in the binary
- **`resume_analyzer.html`**: Added `isFileLoading` guard so Analyze button waits for async file reads
- **`resume_analyzer.html`**: Moved analysis into `setTimeout` so spinner renders before synchronous work begins
- **`resume_analyzer.html`**: Added `showError()` helper to unify error display
