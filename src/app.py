import os
import tempfile

import streamlit as st
from dotenv import load_dotenv

from rag_engine import RAGEngine

load_dotenv()
st.set_page_config(page_title="Lecture Assistant", page_icon="📚")


@st.cache_resource(show_spinner="Loading the embedding model…")
def get_engine():
    return RAGEngine()


def show_sources(hits):
    if not hits:
        return
    with st.expander(f"Passages used ({len(hits)})"):
        for h in hits:
            m = h["metadata"]
            st.markdown(f"**{m['source']}, page {m['page']}** (similarity {1 - h['distance']:.2f})")
            st.text(h["text"])


engine = get_engine()
st.session_state.setdefault("messages", [])

with st.sidebar:
    st.header("Your documents")
    files = st.file_uploader("Add PDFs", type="pdf", accept_multiple_files=True)
    if st.button("Add to library", disabled=not files, type="primary"):
        for f in files:
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, "upload.pdf")
                with open(path, "wb") as out:
                    out.write(f.getvalue())
                try:
                    with st.spinner(f"Reading {f.name}…"):
                        count = engine.index_pdf(path, f.name)
                    st.success(f"Added {f.name} ({count} chunks)")
                except Exception as e:
                    st.error(f"Could not add {f.name}: {e}")

    sources = engine.db.list_sources()
    for name in sources:
        left, right = st.columns([4, 1])
        left.write(name)
        if right.button("✕", key=f"del_{name}", help=f"Remove {name}"):
            engine.db.delete_source(name)
            st.rerun()

    st.divider()
    model = st.text_input("Ollama model", os.getenv("OLLAMA_MODEL", "llama3.2:1b"))
    top_k = st.slider("Passages per question", 1, 8, 3)
    if st.button("Clear chat"):
        st.session_state.messages = []

st.title("Ask your lectures")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["text"])
        show_sources(msg.get("hits"))

if not sources:
    st.info("Add a PDF in the sidebar to start asking questions.")

question = st.chat_input("Ask a question about your documents", disabled=not sources)
if question:
    st.session_state.messages.append({"role": "user", "text": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching and writing…"):
                answer, hits = engine.ask(question, model, top_k)
            st.markdown(answer)
            show_sources(hits)
            st.session_state.messages.append({"role": "assistant", "text": answer, "hits": hits})
        except Exception as e:
            st.error(f"No answer: {e}. Check that Ollama is running and the model is pulled.")
