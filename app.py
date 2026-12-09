import re
import io
import random
from datetime import datetime
from collections import Counter

import streamlit as st
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(page_title="AI College Assistant", page_icon="🎓", layout="wide")

# ---------- Styling ----------
st.markdown(r"""<style>
:root{--ink:#191a29;--muted:#858895;--line:#ececf1;--canvas:#f4f5f8}
.stApp{background:var(--canvas);color:var(--ink)}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:2.2rem;padding-bottom:3rem;max-width:1440px}
[data-testid="stSidebar"]{background:#fbfbfd;border-right:1px solid #e9e9ef}
[data-testid="stSidebar"]>div:first-child{padding:1.35rem 1rem}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#8b8d98}
[data-testid="stSidebar"] h2{color:#202132;font-size:1.05rem;font-weight:750}
[data-testid="stSidebar"] [data-testid="stRadio"]>div{gap:.25rem}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.58rem .72rem;border-radius:10px;color:#686b78!important;font-weight:550}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#f0f0f5}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:#eeeeF4;color:#202132!important;font-weight:750}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:inherit!important}
.brand-box{display:flex;align-items:center;gap:12px;padding:12px 10px;background:white;border:1px solid var(--line);border-radius:14px;margin:.4rem 0 1.5rem}
.brand-icon{width:42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:#242536;color:white;font-size:21px}
.brand-name{color:#202132;font-weight:750;font-size:15px}.brand-sub{color:#999ba5;font-size:11px;margin-top:2px}
.section-label{color:#a0a2ab;font-size:10px;font-weight:800;letter-spacing:.12em;margin:1.1rem .5rem .35rem}
.page-kicker{color:#8b8d98;font-size:13px;font-weight:600;margin-bottom:1rem}
h1{color:#191a29;font-weight:760;letter-spacing:-.045em}h2,h3{color:#202132;letter-spacing:-.025em}
.hero{padding:1.3rem 0 1.2rem;color:var(--ink);background:transparent;margin-bottom:1rem}
.hero h1{font-size:2.45rem;margin:0 0 .45rem}.hero p{color:#858895;font-size:1.08rem;margin:0}
div[data-testid="stMetric"]{background:white;padding:1rem 1.15rem;border-radius:15px;border:1px solid var(--line)}
div[data-testid="stMetric"] label{color:#858895}div[data-testid="stMetric"] [data-testid="stMetricValue"]{color:#202132;font-weight:750}
.card{background:white;padding:1.2rem 1.25rem;border-radius:15px;border:1px solid var(--line);margin-bottom:.85rem;min-height:125px}
.card h3{font-size:1.08rem;margin:.25rem 0 .4rem}.muted{color:#858895;font-size:.92rem;line-height:1.5}
.task-card{background:white;border:1px solid var(--line);border-radius:16px;padding:1.35rem;min-height:285px}
.task-icon{width:52px;height:52px;border-radius:15px;background:#f0f0f7;display:flex;align-items:center;justify-content:center;font-size:25px;margin-bottom:1.1rem}
.task-tag{display:inline-block;background:#f2f2f6;color:#777987;border-radius:6px;padding:4px 8px;font-size:11px;font-weight:650;margin-bottom:.65rem}
.task-card h3{font-size:1.25rem;margin:.2rem 0 .5rem}.task-card p{color:#858895;line-height:1.55;min-height:54px}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:650;border:1px solid #e7e7ed;min-height:42px}
.stButton>button[kind="primary"]{background:#242536;border-color:#242536;color:white}
.stButton>button[kind="primary"]:hover{background:#3a3b4e;border-color:#3a3b4e;color:white}
.stTextInput input,.stTextArea textarea{border-radius:10px}hr{border-color:#ededf1}

/* Compact spacing across all pages */
.block-container { padding-top: 1.35rem !important; padding-bottom: 1.5rem !important; }
[data-testid="stVerticalBlock"] { gap: .75rem; }
[data-testid="stElementContainer"] { margin-bottom: .1rem; }
[data-testid="stFileUploader"] { margin-bottom: .25rem; }
[data-testid="stFileUploaderDropzone"] {
    min-height: 68px !important;
    height: auto !important;
    padding: 8px 12px !important;
    border-radius: 12px !important;
    align-items: center !important;
}
[data-testid="stFileUploaderDropzone"] > div { gap: .45rem !important; }
[data-testid="stFileUploaderDropzoneInstructions"] { padding: 0 !important; }
[data-testid="stFileUploaderDropzoneInstructions"] small { display: none !important; }
[data-testid="stFileUploader"] section { padding: 0 !important; }
[data-testid="stFileUploader"] button { min-height: 36px !important; }
[data-testid="stExpander"] { border-radius: 10px; }
[data-testid="stMetric"] { padding: .8rem 1rem !important; }
.stMarkdown p { margin-bottom: .45rem; }

</style>""", unsafe_allow_html=True)

# ---------- State ----------
defaults = {
    "notes_text": "", "notes_name": "", "chunks": [], "chat": [],
    "summary": "", "questions": [], "quiz": [], "quiz_submitted": False,
    "quiz_score": None, "quizzes_taken": 0, "best_score": 0,
    "questions_generated": 0, "last_activity": "Not started"
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------- Helpers ----------
def clean_text(text):
    text = re.sub(r"[\t ]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def split_chunks(text, size=950, overlap=120):
    text = clean_text(text)
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def tokens(text):
    return set(re.findall(r"[a-zA-Z0-9']+", text.lower()))

def relevant_chunks(question, chunks, limit=3):
    q = tokens(question)
    scored = []
    for chunk in chunks:
        ct = tokens(chunk)
        score = len(q & ct) / max(len(q), 1)
        if score:
            scored.append((score, chunk))
    return [c for _, c in sorted(scored, reverse=True)[:limit]]

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean_text(text)) if len(s.split()) >= 7]

def make_summary(text, count=8):
    sents = sentences(text)
    if not sents:
        return "No readable text was found in this PDF. It may be scanned or image-based."
    words = tokens(text)
    stop = {"the","and","for","are","was","were","with","that","this","from","into","which","their","have","has","will","can","its","not","but","you","your","they","them","a","an","of","to","in","on","is","as","by","or"}
    freq = Counter(w for w in re.findall(r"[a-zA-Z]{3,}", text.lower()) if w not in stop)
    ranked = []
    for i, sent in enumerate(sents):
        stoks = re.findall(r"[a-zA-Z]{3,}", sent.lower())
        score = sum(freq[w] for w in stoks) / max(len(stoks), 1)
        ranked.append((score, i, sent))
    chosen = sorted(sorted(ranked, reverse=True)[:count], key=lambda x: x[1])
    return "\n\n".join("• " + item[2] for item in chosen)

def generate_questions(text, count=10):
    sents = sentences(text)
    stop = {"which","where","there","their","these","those","about","would","could","should","because","while","after","before","between","through","using","used","being","under","over","also","from","with","that","this","have","has","were","will","into","when","what","than","then"}
    scored = []
    for sent in sents:
        ws = re.findall(r"[A-Za-z][A-Za-z-]{3,}", sent)
        useful = [w for w in ws if w.lower() not in stop]
        if len(useful) >= 3:
            scored.append((len(useful), sent))
    scored.sort(reverse=True)
    output = []
    for _, sent in scored:
        q = sent.rstrip(".!?")
        if q not in output:
            output.append(q + ".")
        if len(output) >= count:
            break
    return output

def create_quiz(text, count=5):
    sents = sentences(text)
    candidates = []
    for sent in sents:
        words = re.findall(r"\b[A-Za-z][A-Za-z-]{3,}\b", sent)
        if len(words) >= 7:
            candidates.append((sent, words))
    quiz = []
    for sent, words in candidates:
        if len(quiz) >= count:
            break
        # Prefer a meaningful, non-common word from the sentence.
        answer = max(words, key=lambda w: (len(w), w.lower()))
        question = re.sub(r"\b" + re.escape(answer) + r"\b", "________", sent, count=1)
        pool = list({w for _, ws in candidates for w in ws if w.lower() != answer.lower() and len(w) >= 4})
        random.shuffle(pool)
        options = [answer] + pool[:3]
        options = list(dict.fromkeys(options))
        while len(options) < 4:
            options.append("None of these")
        random.shuffle(options)
        quiz.append({"question": question, "options": options[:4], "answer": answer})
    return quiz

def pdf_bytes(title, body):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 55
    c.setTitle(title)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(48, y, title[:75])
    y -= 28
    c.setFont("Helvetica", 9)
    c.drawString(48, y, f"Generated by AI College Assistant • {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    y -= 30
    c.setFont("Helvetica", 10)
    for paragraph in body.splitlines():
        if not paragraph.strip():
            y -= 10
            continue
        words = paragraph.split()
        line = ""
        for word in words:
            candidate = (line + " " + word).strip()
            if c.stringWidth(candidate, "Helvetica", 10) > width - 96:
                c.drawString(48, y, line)
                y -= 15
                line = word
                if y < 55:
                    c.showPage()
                    y = height - 55
                    c.setFont("Helvetica", 10)
            else:
                line = candidate
        if line:
            c.drawString(48, y, line)
            y -= 15
        if y < 55:
            c.showPage()
            y = height - 55
            c.setFont("Helvetica", 10)
    c.save()
    buffer.seek(0)
    return buffer.getvalue()

def require_notes():
    if not st.session_state.notes_text:
        st.warning("Upload a PDF from **Upload Notes** first to use this feature.")
        return False
    return True

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("""
    <div class="brand-box"><div class="brand-icon">🎓</div>
    <div><div class="brand-name">StudySpace</div><div class="brand-sub">AI College Assistant</div></div></div>
    <div class="section-label">MAIN MENU</div>""", unsafe_allow_html=True)
    page = st.radio("Navigation", [
        "🏠 Home", "📂 Upload Notes", "💬 Chat with Notes", "📝 PDF Summarizer",
        "⭐ Exam Questions", "🧠 Quiz Generator", "📊 Study Dashboard", "📄 PDF Reports"
    ], label_visibility="collapsed")
    st.markdown('<div class="section-label">YOUR WORKSPACE</div>', unsafe_allow_html=True)
    st.markdown("**Current document**")
    st.caption(st.session_state.notes_name or "No PDF uploaded")
    if st.session_state.notes_text:
        st.success(f"{len(st.session_state.notes_text):,} characters extracted")
    st.markdown("---")
    st.caption("A calm space to learn, revise and prepare.")

# ---------- Pages ----------
if page == "🏠 Home":
    st.markdown('<div class="page-kicker">⌂ &nbsp; HOME / GETTING STARTED</div>', unsafe_allow_html=True)
    st.markdown("""<div class="hero"><h1>Welcome to StudySpace!</h1>
    <p>Organize your learning, make the most of your notes and prepare with confidence.</p></div>""", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Documents uploaded", "1" if st.session_state.notes_text else "0")
    c2.metric("Quizzes completed", st.session_state.quizzes_taken)
    c3.metric("Best quiz score", f"{st.session_state.best_score}%")
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Getting started")
    st.caption("A few simple steps to set up your study workspace.")
    tasks = [
        ("📄", "1 MIN · FIRST STEP", "Upload your study notes", "Add a PDF and turn your class material into searchable study notes.", "📂 Upload Notes"),
        ("💬", "2 MIN · EXPLORE", "Ask questions about notes", "Find relevant passages in your uploaded material whenever you need them.", "💬 Chat with Notes"),
        ("🧠", "3 MIN · PRACTICE", "Create your first quiz", "Check your understanding with a multiple-choice quiz based on your notes.", "🧠 Quiz Generator")
    ]
    cols = st.columns(3, gap="large")
    for col, (icon, tag, title, desc, target) in zip(cols, tasks):
        with col:
            st.markdown(f'<div class="task-card"><div class="task-icon">{icon}</div><span class="task-tag">✦ &nbsp; {tag}</span><h3>{title}</h3><p>{desc}</p></div>', unsafe_allow_html=True)
            if st.button("Open feature  →", key="home_" + target, use_container_width=True):
                st.session_state.home_target = target
                st.rerun()
    if "home_target" in st.session_state:
        target = st.session_state.pop("home_target")
        st.info(f"Choose **{target}** from the sidebar to continue.")
    if not st.session_state.notes_text:
        st.info("Tip: Start by uploading a text-based PDF from the sidebar. Your study tools will become available after processing it.")

elif page == "📂 Upload Notes":
    st.title("📂 Upload your study notes")
    st.write("Upload a text-based PDF. The app extracts its text locally in this session.")
    uploaded = st.file_uploader("Choose PDF notes", type=["pdf"])
    if uploaded is not None:
        if st.button("Process PDF", type="primary"):
            try:
                reader = PdfReader(uploaded)
                extracted = "\n\n".join((p.extract_text() or "") for p in reader.pages)
                extracted = clean_text(extracted)
                if not extracted:
                    st.error("No selectable text was found. This may be a scanned PDF; run OCR on it first.")
                else:
                    st.session_state.notes_text = extracted
                    st.session_state.notes_name = uploaded.name
                    st.session_state.chunks = split_chunks(extracted)
                    st.session_state.chat = []
                    st.session_state.summary = ""
                    st.session_state.questions = []
                    st.session_state.last_activity = "Uploaded notes"
                    st.success(f"Done! Extracted {len(extracted):,} characters from {len(reader.pages)} pages.")
            except Exception as e:
                st.error(f"Could not read this PDF: {e}")
    if st.session_state.notes_text:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Loaded document")
        st.write(st.session_state.notes_name)
        st.caption(f"{len(st.session_state.chunks)} searchable text sections")
        with st.expander("Preview extracted text"):
            st.text(st.session_state.notes_text[:5000])
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "💬 Chat with Notes":
    st.title("💬 Chat with Your Study Notes")
    st.caption("Ask a question. Answers are grounded in matching passages from your uploaded PDF.")
    if require_notes():
        for item in st.session_state.chat:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])
        prompt = st.chat_input("Example: Explain the main functions of the data link layer")
        if prompt:
            st.session_state.chat.append({"role": "user", "content": prompt})
            matches = relevant_chunks(prompt, st.session_state.chunks)
            if matches:
                answer = "Here are the most relevant points I found in your notes:\n\n" + "\n\n---\n\n".join(matches)
                answer += "\n\n*Tip: This is a notes-based extract, not an independently verified AI-generated explanation.*"
            else:
                answer = "I couldn't find a close match in the uploaded notes. Try using the exact topic or keywords from your PDF."
            st.session_state.chat.append({"role": "assistant", "content": answer})
            st.session_state.last_activity = "Chatted with notes"
            st.rerun()
        if st.button("Clear chat"):
            st.session_state.chat = []
            st.rerun()

elif page == "📝 PDF Summarizer":
    st.title("📝 PDF Summarizer")
    if require_notes():
        count = st.slider("Summary length (key points)", 4, 15, 8)
        if st.button("Generate summary", type="primary"):
            st.session_state.summary = make_summary(st.session_state.notes_text, count)
            st.session_state.last_activity = "Generated summary"
        if st.session_state.summary:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(st.session_state.summary)
            st.markdown("</div>", unsafe_allow_html=True)
            st.download_button("⬇️ Download summary as PDF",
                data=pdf_bytes("Study Notes Summary", st.session_state.summary),
                file_name="study_summary.pdf", mime="application/pdf")

elif page == "⭐ Exam Questions":
    st.title("⭐ Important Exam & Revision Questions")
    st.write("Creates revision prompts from longer sentences in your uploaded notes.")
    if require_notes():
        n = st.slider("Number of questions", 5, 20, 10)
        if st.button("Generate questions", type="primary"):
            st.session_state.questions = generate_questions(st.session_state.notes_text, n)
            st.session_state.questions_generated += len(st.session_state.questions)
            st.session_state.last_activity = "Generated exam questions"
        if st.session_state.questions:
            for i, q in enumerate(st.session_state.questions, 1):
                st.markdown(f'<div class="card"><b>Q{i}.</b> {q}</div>', unsafe_allow_html=True)
            st.download_button("⬇️ Download questions as PDF",
                data=pdf_bytes("Exam Revision Questions", "\n".join(f"Q{i}. {q}" for i, q in enumerate(st.session_state.questions, 1))),
                file_name="exam_questions.pdf", mime="application/pdf")

elif page == "🧠 Quiz Generator":
    st.title("🧠 Quiz Generator")
    st.write("Generate a multiple-choice practice quiz from your notes.")
    if require_notes():
        n = st.slider("Number of questions", 3, 10, 5)
        if st.button("Create new quiz", type="primary"):
            st.session_state.quiz = create_quiz(st.session_state.notes_text, n)
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = None
            st.session_state.last_activity = "Created quiz"
        if st.session_state.quiz:
            if not st.session_state.quiz_submitted:
                with st.form("quiz_form"):
                    answers = {}
                    for i, q in enumerate(st.session_state.quiz):
                        st.markdown(f"**Q{i+1}. {q['question']}**")
                        answers[i] = st.radio("Choose one", q["options"], key=f"quiz_{i}", index=None, label_visibility="collapsed")
                    submitted = st.form_submit_button("Submit quiz", type="primary")
                if submitted:
                    score = sum(1 for i, q in enumerate(st.session_state.quiz) if answers.get(i) and answers[i].lower() == q["answer"].lower())
                    st.session_state.quiz_score = round(score / len(st.session_state.quiz) * 100)
                    st.session_state.quiz_submitted = True
                    st.session_state.quizzes_taken += 1
                    st.session_state.best_score = max(st.session_state.best_score, st.session_state.quiz_score)
                    st.session_state.last_activity = "Completed quiz"
                    st.rerun()
            else:
                score = st.session_state.quiz_score
                st.success(f"Your score: {score}%")
                for i, q in enumerate(st.session_state.quiz):
                    st.markdown(f"**Q{i+1}. {q['question']}**")
                    st.write(f"Correct answer: **{q['answer']}**")
                if st.button("Try again with a new quiz"):
                    st.session_state.quiz = []
                    st.session_state.quiz_submitted = False
                    st.rerun()

elif page == "📊 Study Dashboard":
    st.title("📊 Study Dashboard")
    a, b, c = st.columns(3)
    a.metric("Documents loaded", 1 if st.session_state.notes_text else 0)
    b.metric("Quizzes completed", st.session_state.quizzes_taken)
    c.metric("Best quiz score", f"{st.session_state.best_score}%")
    st.subheader("Activity")
    st.write(f"Last activity: **{st.session_state.last_activity}**")
    st.write(f"Exam/revision prompts generated: **{st.session_state.questions_generated}**")
    if st.session_state.notes_text:
        st.progress(min(st.session_state.best_score / 100, 1.0), text="Best quiz score")
        st.caption(f"Active document: {st.session_state.notes_name}")
    else:
        st.info("Upload your first PDF to begin tracking your study activity.")

elif page == "📄 PDF Reports":
    st.title("📄 Downloadable PDF Reports")
    st.write("Create a combined revision report from your current session.")
    if require_notes():
        if st.button("Build study report", type="primary"):
            sections = [f"Source document: {st.session_state.notes_name}", ""]
            if st.session_state.summary:
                sections += ["SUMMARY", st.session_state.summary, ""]
            if st.session_state.questions:
                sections += ["EXAM & REVISION QUESTIONS"]
                sections += [f"{i}. {q}" for i, q in enumerate(st.session_state.questions, 1)]
                sections.append("")
            if st.session_state.quiz_score is not None:
                sections += [f"Latest quiz score: {st.session_state.quiz_score}%", ""]
            sections += ["Study activity", f"Quizzes completed: {st.session_state.quizzes_taken}",
                         f"Best quiz score: {st.session_state.best_score}%",
                         f"Last activity: {st.session_state.last_activity}"]
            st.session_state.report_pdf = pdf_bytes("AI College Assistant Study Report", "\n".join(sections))
            st.success("Your report is ready.")
        if "report_pdf" in st.session_state:
            st.download_button("⬇️ Download complete study report",
                data=st.session_state.report_pdf, file_name="AI_College_Assistant_Report.pdf",
                mime="application/pdf")

st.sidebar.caption("Local demo • Your PDF is processed in this app session")
