# AI College Assistant

A clean, modern Streamlit study workspace with a redesigned light interface. It runs locally on your computer and includes:
- Home dashboard and sidebar navigation
- PDF upload and text extraction
- Notes chat using keyword-based passage retrieval
- Extractive PDF summarizer
- Revision-question generator
- Multiple-choice quiz with scoring
- Study activity dashboard
- Downloadable summary, question and combined report PDFs

## 1. Requirements
- Windows 10/11
- Python 3.10 or newer
- VS Code

## 2. Open the project
1. Extract `AI_College_Assistant.zip`.
2. Open VS Code.
3. Select **File > Open Folder** and choose the `AI_College_Assistant` folder.
4. Open **Terminal > New Terminal**.

## 3. Create and activate a virtual environment (recommended)
```powershell
py -m venv .venv
.venv\Scripts\activate
```
If PowerShell blocks activation, use Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

## 4. Install packages
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the app
```powershell
python -m streamlit run app.py
```
Streamlit will print a local address, usually `http://localhost:8501`. Open it in your browser.

## How to use
1. Select **Upload Notes** from the sidebar.
2. Choose a text-based PDF and click **Process PDF**.
3. Open Chat, Summarizer, Exam Questions or Quiz Generator.
4. Use PDF Reports to create and download a combined report.

## Important notes
- This is a local, rule-based study assistant. It does not call an external AI model or require an API key.
- Chat retrieves relevant text passages from the uploaded notes; it does not generate human-like explanations.
- Summary and question generation are heuristic/extractive. Check generated material against your syllabus and textbook.
- Scanned/image-only PDFs may not contain selectable text. OCR them first, then upload the searchable PDF.
- Uploaded content and progress are stored in Streamlit session memory. They reset when the session/server restarts.
- PDF parsing works best with selectable text and standard document layouts.
