# Viva Coach

A free AI study app that quizzes you from your own notes, marks your answers and shows what to revise. The AI runs on your own computer.

## Features
- Upload TXT or PDF notes (first 3,000 characters are used)
- Mentor, Examiner and Interviewer styles
- Easy, Medium and Hard questions
- Score, streak and revision topics

## Run it
1. Install [Ollama](https://ollama.com), then run `ollama pull llama3.2:3b`
2. Download this repo and open its folder in a terminal
3. Run `python3 -m http.server 8000`
4. Open `http://localhost:8000`

## Streamlit version
```bash
pip install streamlit ollama pypdf
streamlit run app.py
```
