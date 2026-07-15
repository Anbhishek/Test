# AI Email Automation Agent with Context-Aware RAG

A sophisticated backend and frontend system designed to automate professional email generation. This agent uses **Retrieval-Augmented Generation (RAG)** to scan company documents (PDFs/TXTs) and inject relevant context into **Google Gemini AI**, ensuring every email is accurate, branded, and purposeful.

---
• Built a full-stack system that automates professional email generation using a context-aware Retrieval
Augmented Generation (RAG) pipeline 
• Designed backend with FastAPI and an interactive frontend using Streamlit for end-to-end email automation 
• Implemented semantic search using HuggingFace embeddings and FAISS vector store for context retrieval 
• Integrated secure email delivery via SMTP over SSL (Gmail)

---

# Project Structure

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

## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Frontend UI | Streamlit |
| AI Model | Google Gemini 2.5 Flash |
| Embeddings | HuggingFace `all-MiniLM-L6-v2` |
| Vector Store | FAISS (Facebook AI Similarity Search) |
| Orchestration | LangChain |
| Email Delivery | SMTP over SSL (Gmail) |

<img width="955" height="499" alt="Screenshot 2026-05-20 122655" src="https://github.com/user-attachments/assets/5b1f3669-14b8-4400-ae9e-3bae7000cdce" />
---
---
<img width="950" height="509" alt="Screenshot 2026-05-20 122716" src="https://github.com/user-attachments/assets/cb57f707-48b8-4b8c-885f-8f9bebaea7ca" />
---
---
<img width="953" height="485" alt="Screenshot 2026-05-20 122828" src="https://github.com/user-attachments/assets/2a9c298c-9cb1-4665-a4bb-419dc9f74deb" />
---



