"""
rag_service.py  –  RAG context retrieval (v2)

Fixes vs original:
  • Graceful degradation: if data/ is empty or missing, app still starts
    (returns empty context instead of crashing at import time)
  • Skips unsupported file types silently instead of crashing
  • Logs chunk count per file (easier debugging)
  • add_to_knowledge_base handles empty vector_db (first-time add)
  • Uses agent_logger (consistent with rest of app) instead of print()
  • chunk_size / chunk_overlap tuned for email-sized documents
"""

import os
from typing import List

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

from utils.logger import agent_logger

load_dotenv()

_SUPPORTED = {".txt", ".pdf"}


class RAGService:
    def __init__(self):
        agent_logger.info("[RAGService] Loading embedding model …")
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_db  = None
        self._initialize_knowledge_base()

    # ── Build FAISS index ───────────────────────────────────────────────
    def _initialize_knowledge_base(self):
        data_folder = "data"

        if not os.path.exists(data_folder):
            agent_logger.warning(
                "[RAGService] 'data/' folder not found. "
                "RAG will return empty context until files are added."
            )
            return

        documents = []

        for file_name in sorted(os.listdir(data_folder)):
            _, ext = os.path.splitext(file_name)
            if ext.lower() not in _SUPPORTED:
                continue

            file_path = os.path.join(data_folder, file_name)
            try:
                if ext.lower() == ".txt":
                    loader = TextLoader(file_path, encoding="utf-8")
                elif ext.lower() == ".pdf":
                    loader = PyPDFLoader(file_path)
                else:
                    continue

                loaded = loader.load()
                agent_logger.info(
                    f"[RAGService] Loaded {len(loaded)} page(s) from '{file_name}'"
                )
                documents.extend(loaded)

            except Exception as exc:
                agent_logger.warning(
                    f"[RAGService] Skipping '{file_name}' — error: {exc}"
                )

        if not documents:
            agent_logger.warning(
                "[RAGService] No documents loaded from 'data/'. "
                "RAG will return empty context. "
                "Add .txt or .pdf files to the data/ folder and restart."
            )
            return

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=80,
        )
        chunks = splitter.split_documents(documents)

        self.vector_db = FAISS.from_documents(chunks, self.embeddings)

        agent_logger.info(
            f"[RAGService] ✅ Knowledge base ready: "
            f"{len(chunks)} chunks from {len(documents)} page(s)."
        )

    # ── Retrieve context ────────────────────────────────────────────────
    def get_relevant_context(self, query: str, k: int = 6) -> str:
        """
        Return the top-k most relevant document chunks for `query`.
        Returns an empty string if the knowledge base is empty.
        """
        if not self.vector_db:
            agent_logger.warning(
                "[RAGService] No knowledge base loaded — returning empty context."
            )
            return ""

        if not query or not query.strip():
            return ""

        try:
            results = self.vector_db.similarity_search(query.strip(), k=k)
            context = "\n---\n".join(doc.page_content for doc in results)
            agent_logger.info(
                f"[RAGService] Retrieved {len(results)} chunk(s) for query: "
                f"'{query[:60]}'"
            )
            return context

        except Exception as exc:
            agent_logger.error(f"[RAGService] Retrieval error: {exc}")
            return ""

    # ── Dynamic update ──────────────────────────────────────────────────
    def add_to_knowledge_base(self, new_texts: List[str]):
        """Add new text snippets to the in-memory FAISS index at runtime."""
        if not new_texts:
            return

        if self.vector_db:
            self.vector_db.add_texts(new_texts)
            agent_logger.info(
                f"[RAGService] Added {len(new_texts)} new text(s) to knowledge base."
            )
        else:
            # Bootstrap from scratch if no index yet
            self.vector_db = FAISS.from_texts(new_texts, self.embeddings)
            agent_logger.info(
                f"[RAGService] Created new knowledge base with "
                f"{len(new_texts)} text(s)."
            )


# Singleton
rag_assistant = RAGService()