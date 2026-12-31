import json
from pathlib import Path
import ollama
from pypdf import PdfReader
import streamlit as st

MODES = {"Mentor": "a supportive mentor", "Examiner": "a strict university examiner",
         "Interviewer": "a job interviewer"}
s = st.session_state
SAVE = Path("progress.json")
if "history" not in s and SAVE.exists():
    s.update(json.loads(SAVE.read_text()))
s.setdefault("history", [])
s.setdefault("streak", 0)

st.markdown("""<style>
.stApp {background:#0f172a;}
.stButton button {background:#6366f1; color:#fff; border:0; border-radius:8px;}
[data-testid="stMetric"] {border-left:3px solid #22d3ee; padding-left:12px;}
</style>""", unsafe_allow_html=True)

def ask_ai(prompt, **extra):
    return ollama.generate(model="llama3.2:3b", prompt=prompt,
                           keep_alive="30m", **extra)["response"]

st.title("Viva Coach")
st.caption("Practise the viva before the real one.")
mode = st.radio("Style", list(MODES), horizontal=True)
level = st.select_slider("Difficulty", ["Easy", "Medium", "Hard"])
file = st.file_uploader("Your notes (.txt or .pdf)", type=["txt", "pdf"])

if file:
    if file.name.lower().endswith(".pdf"):
        notes = " ".join(page.extract_text() or "" for page in PdfReader(file).pages)[:3000]
    else:
        notes = file.getvalue().decode("utf-8", errors="ignore")[:3000]
    if not notes.strip():
        st.error("No text found. Try a PDF with selectable text.")
        st.stop()
    if st.button("Next question"):
        with st.spinner("Preparing your question..."):
            s.question = ask_ai(f"You are {MODES[mode]}. Ask one {level} viva question "
                                f"from these notes. Give only the question.\n\n{notes}")
            s.done = False

    if "question" in s:
        st.info(s.question)
        answer = st.text_area("Your answer", key=s.question)
        if st.button("Submit answer", disabled=s.get("done", False)) and answer:
            with st.spinner("Marking..."):
                raw = ask_ai(f"You are {MODES[mode]}. Notes:\n{notes}\nQuestion: {s.question}\n"
                             f"Answer: {answer}\nReply in JSON with keys score (0 to 10), "
                             "feedback (one line), topic (2 words).", format="json")
            try:
                result = json.loads(raw)
                score = int(result["score"])
                s.history.append((score, str(result["topic"])))
                s.streak = s.streak + 1 if score >= 7 else 0
                s.done = True
                SAVE.write_text(json.dumps({"history": s.history, "streak": s.streak}))
                st.success(f"{score}/10. {result['feedback']}")
            except (ValueError, KeyError, TypeError):
                st.warning("Couldn't mark that one. Submit again.")

if s.history:
    scores = [h[0] for h in s.history]
    a, b, c = st.columns(3)
    a.metric("Answered", len(scores))
    b.metric("Average", f"{sum(scores)/len(scores):.1f}")
    c.metric("Streak", s.streak)
    weak = sorted({t for n, t in s.history if n < 7})
    if weak:
        st.write("**Revise:** " + ", ".join(weak))
