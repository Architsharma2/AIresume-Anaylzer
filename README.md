# AI Resume Studio

A Streamlit application for resume analysis and resume creation.

## Features

- PDF and DOCX resume text extraction
- Job-description skill matching and missing-skill analysis
- Basic contact-information extraction
- Resume improvement suggestions and ATS-oriented checklist
- Manual and job-description-guided resume creation
- DOCX resume export with optional profile photo
- Dark liquid-glass interface with responsive layout and lightweight CSS effects

## Requirements

- Python 3.10 or newer
- Windows setup scripts are included; the app can also be run manually on macOS/Linux.

## Windows setup

1. Extract the project ZIP.
2. Open the extracted `resume-analyzer` folder.
3. Double-click `setup.bat` and wait for dependency installation.
4. Double-click `Run App.bat`.

Or run these commands in PowerShell from the project folder:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, you can skip activation and run:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

## Project structure

```text
resume-analyzer/
├── app.py
├── requirements.txt
├── setup.bat
├── Run App.bat
├── .gitignore
├── sample_resumes/
└── utils/
    ├── __init__.py
    ├── extractor.py
    ├── matcher.py
    ├── parser.py
    ├── resume_export.py
    └── scorer.py
```

## Notes on scoring

The match score is a transparent, rule-based estimate based on detected technical skills, soft skills, and a small resume-completeness component. It is not an official ATS score, a hiring prediction, or a guarantee that a resume will pass an employer's screening system.

Scanned/image-only PDFs may not contain extractable text. Use a text-based PDF or DOCX; OCR support is not included in this version.

## Upload safety

Resume uploads are processed locally by this application. The parser currently accepts PDF and DOCX files up to 10 MB. Do not upload files you do not have permission to process.


## V4 — Spectrum Liquid Glass + Writing Review

- Added a multicolour animated ambient background (cyan, violet, teal and blue).
- Added a page-entry fade/slide animation on Streamlit reruns.
- Refined liquid-glass button hover, highlight and glow effects.
- Added a **Writing Review** workspace that flags common generic phrases, repeated words and low use of concrete action evidence.
- Added an evidence-based project-bullet draft builder using only details entered by the user.

### Important limitation
Writing Review is **not an AI detector**. AI-authorship detectors are not reliable enough to establish who wrote a resume, and this app does not claim to identify AI-written text or guarantee detector avoidance. The review is intended to improve specificity, clarity and truthful personal evidence. Verify every generated draft before using it.

### Run
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
