# 🎙️ AI Video Assistant

Turn long videos and meeting recordings into clear, useful notes. Give it a YouTube URL or a local file, and it transcribes the content, pulls out what matters and answers your questions about it.

## ✨ Features

- 🔗 Accepts YouTube URLs and local audio or video files
- 🗣️ Supports English and Hinglish
- 📝 Generates a full transcript, title and summary
- ✅ Extracts action items, key decisions and open questions
- 💬 Lets you chat with your video using Retrieval-Augmented Generation (RAG)
- 🖥️ Offers both a Streamlit web app and a command-line interface

## ⚙️ How it works

1. The input is processed into audio chunks.
2. The chunks are transcribed to text.
3. The transcript is summarized and analyzed.
4. A RAG pipeline is built so you can ask questions about it.

## 🚀 Getting started

```bash
pip install -r requirements.txt
```

Add your API keys to a `.env` file, then run:

```bash
streamlit run app.py    # web app
python main.py          # command line
```
