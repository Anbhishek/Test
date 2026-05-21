# 📧 AI Email Automation Agent with Context-Aware RAG

A sophisticated backend and frontend system designed to automate professional email generation. This agent uses **Retrieval-Augmented Generation (RAG)** to scan company documents (PDFs/TXTs) and inject relevant context into **Google Gemini AI**, ensuring every email is accurate, branded, and purposeful.

---

## 🌟 Key Features

- **Multi-Format RAG** — Automatically parses and indexes `.pdf` and `.txt` files from a dedicated `/data` folder.
- **Local Embeddings** — Uses `all-MiniLM-L6-v2` via HuggingFace for fast, cost-effective vector search.
- **Gemini AI Core** — Powered by Gemini 2.5 Flash with strict JSON output formatting.
- **Streamlit UI** — User-friendly frontend for entering sender details, purpose, and tone.
- **Async Workflow** — FastAPI handles heavy AI generation in the background to prevent UI freezing.

---

## 📂 Project Structure

```
├── main.py               # FastAPI Backend Entry Point
├── streamlit_app.py      # Streamlit Frontend Interface
├── config.py             # Environment & Pydantic Settings
├── data/                 # Store company PDFs/TXTs here (Context Source)
├── services/
│   ├── ai_service.py     # Gemini API & JSON Parsing
│   ├── rag_service.py    # FAISS Vector DB & Document Loading
│   └── email_service.py  # SMTP / Gmail Logic
├── utils/
│   └── logger.py         # System Activity Logs
├── logs/                 # Auto-generated log files
├── .env                  # API Keys & Credentials (excluded from Git)
└── requirements.txt      # Python Dependencies
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Frontend UI | Streamlit |
| AI Model | Google Gemini 2.5 Flash |
| Embeddings | HuggingFace `all-MiniLM-L6-v2` |
| Vector Store | FAISS (Facebook AI Similarity Search) |
| Orchestration | LangChain |
| Email Delivery | SMTP over SSL (Gmail) |

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/iSpark-Platform/ai-email-agent-rag.git
cd ai-email-agent-rag
```

### 2. Set up a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_key
SMTP_EMAIL=your_gmail@gmail.com
SMTP_PASSWORD=your_gmail_app_password
```


### 5. Add your knowledge base

Drop your company profile, pricing lists, or email templates (`.pdf` or `.txt`) into the `/data` folder. The RAG system will automatically pick them up on startup.

---

## 🚀 Running the Application

This project requires **two terminals running simultaneously**.

### Terminal 1 — Start the Backend (FastAPI)

```bash
uvicorn main:app --reload
```

The API will be live at: `http://127.0.0.1:8000`  
Interactive API docs available at: `http://127.0.0.1:8000/docs`

### Terminal 2 — Start the Frontend (Streamlit)

```bash
streamlit run streamlit_app.py
```

The UI will open automatically in your browser at: `http://localhost:8501`

---

## 🧠 How It Works

```
1. Ingestion   →  On startup, RAG service reads all files in /data,
                  chunks them, and builds a FAISS vector index.

2. Retrieval   →  When you submit a "Purpose", the system queries
                  the index for the top 6 most relevant text chunks.

3. Generation  →  Gemini receives your intent + retrieved context
                  and drafts a high-quality, structured email.

4. Delivery    →  The email is sent via Gmail SMTP and the full
                  activity is logged to the /logs directory.
```

---

## 📩 API Reference

### `POST /generate-and-send/`

Generates a context-aware email and delivers it via Gmail SMTP.

**Request Body:**

```json
{
  "sender_name": "Your Name",
  "recipient_email": "client@example.com",
  "purpose": "Follow up on the AI implementation proposal",
  "tone": "professional"
}
```

**Response:** Confirmation with generation status and delivery result.

---

## 🛡️ Security Notes

- Use a **Gmail App Password** (not your main account password) for `SMTP_PASSWORD`. Generate one at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
- The `.env` file and `__pycache__` are excluded via `.gitignore` to prevent credential leaks.
- Rotate your `GEMINI_API_KEY` periodically via [Google AI Studio](https://aistudio.google.com/).

---

## 📄 License

This project is intended for educational and internal use. Please review [Google Gemini's usage policies](https://ai.google.dev/gemini-api/terms) before deploying to production.