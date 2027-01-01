"""Joins your lessons 2-7 into one object the UI can call."""
import os
from pathlib import Path

from document_loader import load_pdf
from chunking import split_text
from embeddings import EmbeddingModel
from vector_database import VectorDatabase
from retrieval import Retriever
from llm import LocalLLM


class RAGEngine:
    def __init__(self):
        self.embedder = EmbeddingModel()
        self.db = VectorDatabase()
        self.retriever = Retriever(self.embedder, self.db)

    def index_pdf(self, path, source):
        chunks = []
        for page in load_pdf(path):
            for i, text in enumerate(split_text(page["text"], 500, 50), start=1):
                chunks.append({
                    "id": f"{Path(source).stem}_page_{page['page']}_chunk_{i}",
                    "text": text,
                    "metadata": {"source": source, "page": page["page"], "chunk_index": i},
                })
        if not chunks:
            raise ValueError("No readable text. Scanned PDFs need OCR first.")

        embeddings = self.embedder.generate_embeddings([c["text"] for c in chunks])
        self.db.delete_source(source)  # remove the old copy before saving the new one
        self.db.add_chunks(chunks, embeddings)
        return len(chunks)

    def ask(self, question, model, top_k, history=None):
        previous = [
            m.get("text", "") for m in (history or [])
            if m.get("role") == "user" and m.get("text") != question
        ]
        search = f"{previous[-1]} {question}" if previous else question
        hits = self.retriever.retrieve(search, top_k)
        context = "\n\n".join(
            f"[{h['metadata']['source']}, page {h['metadata']['page']}]\n{h['text']}"
            for h in hits
        )
        llm = LocalLLM(model or os.getenv("OLLAMA_MODEL", "llama3.2:1b"))
        return llm.generate_answer(question, context), hits, search
