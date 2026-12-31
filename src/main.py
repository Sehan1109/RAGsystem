# # # STEP 01
# # # print("Welcome to RAG Development!")

# # # name = "AI Knowledge Assistant"

# # # print(f"Project Name: {name}")

# # # print("Our RAG journey starts here!")


# # # STEP 02
# # # import fitz

# # # # Step 1: Open PDF document
# # # pdf_path = "documents/02.notes-1.pdf"

# # # document = fitz.open(pdf_path)

# # # # Step 2: Get total number of pages
# # # print("Total Pages:", len(document))

# # # # Step 3: Extract text from every page
# # # all_text = ""

# # # for page_number, page in enumerate(document, start=1):

# # #     page_text = page.get_text()

# # #     print(f"\nProcessing Page {page_number}")

# # #     all_text += page_text + "\n"

# # # # Step 4: Display extracted text
# # # print("\n========== EXTRACTED TEXT ==========")

# # # print(all_text)

# # # # Step 5: Display total characters
# # # print("\nTotal Characters:", len(all_text))


# # # STEP 03
# # import fitz
# # from chunking import split_text

# # # Step 1: Load PDF
# # pdf_path = "documents/02.notes-1.pdf"

# # document = fitz.open(pdf_path)

# # # Step 2: Extract text
# # all_text = ""

# # for page_number, page in enumerate(document, start=1):

# #     page_text = page.get_text()

# #     all_text += page_text + "\n"

# # print("PDF extracted successfully!")

# # # Step 3: Split extracted text
# # chunks = split_text(
# #     all_text,
# #     chunk_size=500,
# #     overlap=50
# # )

# # # Step 4: Display chunks
# # print("Total Chunks:", len(chunks))

# # for i, chunk in enumerate(chunks):

# #     print(f"\n========== CHUNK {i + 1} ==========")

# #     print(chunk)

# # document.close()




# from document_loader import load_pdf
# from chunking import split_text
# from embeddings import EmbeddingModel
# from vector_database import VectorDatabase
# from retrieval import Retriever


# def main():

#     print("\n===== RAG RETRIEVAL SYSTEM =====")

#     # STEP 1: Load PDF
#     pdf_path = "documents/lecture_01.pdf"

#     pages = load_pdf(pdf_path)

#     print("PDF loaded successfully!")
#     print("Pages extracted:", len(pages))

#     if not pages:
#         print("No readable text found in PDF.")
#         return

#     # STEP 2: Split text into chunks
#     all_chunks = []

#     for page_data in pages:

#         page_number = page_data["page"]

#         page_text = page_data["text"]

#         text_chunks = split_text(
#             page_text,
#             chunk_size=500,
#             overlap=50
#         )

#         for index, chunk_text in enumerate(
#             text_chunks,
#             start=1
#         ):

#             all_chunks.append({

#                 "id": (
#                     f"lecture_01_page_{page_number}"
#                     f"_chunk_{index}"
#                 ),

#                 "text": chunk_text,

#                 "metadata": {
#                     "source": "lecture_01.pdf",
#                     "page": page_number,
#                     "chunk_index": index
#                 }

#             })

#     print("Total chunks created:", len(all_chunks))

#     # STEP 3: Load embedding model
#     embedding_model = EmbeddingModel()

#     # STEP 4: Generate embeddings
#     texts = [
#         chunk["text"] for chunk in all_chunks
#     ]

#     embeddings = embedding_model.generate_embeddings(
#         texts
#     )

#     print("Embeddings generated successfully!")

#     # STEP 5: Store in ChromaDB
#     vector_db = VectorDatabase()

#     vector_db.add_chunks(
#         all_chunks,
#         embeddings
#     )

#     # STEP 6: Initialize retriever
#     retriever = Retriever(
#         embedding_model,
#         vector_db
#     )

#     # STEP 7: Ask a question
#     print("\n===== ASK YOUR QUESTION =====")

#     question = input("Enter your question: ")

#     if not question.strip():
#         print("Please enter a question.")
#         return

#     # STEP 8: Retrieve relevant information
#     results = retriever.retrieve(
#         question,
#         top_k=3
#     )

#     # STEP 9: Display results
#     print("\n===== RETRIEVED INFORMATION =====")

#     if not results:
#         print("No relevant information found.")
#         return

#     for index, result in enumerate(results, start=1):

#         print(f"\nResult {index}")

#         print("Source:", result["metadata"]["source"])

#         print("Page:", result["metadata"]["page"])

#         print("Distance:", result["distance"])

#         print("Content:")

#         print(result["text"])


# if __name__ == "__main__":

#     main()



from document_loader import load_pdf
from chunking import split_text
from embeddings import EmbeddingModel
from vector_database import VectorDatabase
from retrieval import Retriever
from llm import LocalLLM


def main():

    print("\n===== RAG QUESTION ANSWERING SYSTEM =====")

    # 1. Load PDF
    pdf_path = "documents/lecture_01.pdf"

    pages = load_pdf(pdf_path)

    print("PDF loaded successfully!")
    print("Pages extracted:", len(pages))

    if not pages:
        print("No readable text found in PDF.")
        return

    # 2. Create chunks
    all_chunks = []

    for page_data in pages:

        page_number = page_data["page"]
        page_text = page_data["text"]

        text_chunks = split_text(
            page_text,
            chunk_size=500,
            overlap=50
        )

        for index, chunk_text in enumerate(
            text_chunks,
            start=1
        ):

            all_chunks.append({
                "id": f"lecture_01_page_{page_number}_chunk_{index}",
                "text": chunk_text,
                "metadata": {
                    "source": "lecture_01.pdf",
                    "page": page_number,
                    "chunk_index": index
                }
            })

    print("Total chunks created:", len(all_chunks))

    # 3. Generate embeddings
    embedding_model = EmbeddingModel()

    texts = [
        chunk["text"]
        for chunk in all_chunks
    ]

    embeddings = embedding_model.generate_embeddings(texts)

    print("Embeddings generated!")

    # 4. Store in ChromaDB
    vector_db = VectorDatabase()

    vector_db.add_chunks(all_chunks, embeddings)

    # 5. Initialize Retriever
    retriever = Retriever(
        embedding_model,
        vector_db
    )

    # 6. Initialize Local LLM
    llm = LocalLLM()

    print("\n===== ASK YOUR QUESTION =====")

    question = input("Enter your question: ")

    if not question.strip():
        print("Please enter a question.")
        return

    # 7. Retrieve relevant chunks
    retrieved_chunks = retriever.retrieve(
        question,
        top_k=3
    )

    if not retrieved_chunks:
        print("No relevant information found.")
        return

    # 8. Build context
    context_parts = []

    for chunk in retrieved_chunks:

        source = chunk["metadata"]["source"]
        page = chunk["metadata"]["page"]

        context_parts.append(
            f"""
            Source: {source}
            Page: {page}

            Content:
            {chunk["text"]}
            """
        )

    context = "\n\n".join(context_parts)

    # 9. Generate answer using Ollama
    print("\nGenerating answer...")

    answer = llm.generate_answer(
        question,
        context
    )

    # 10. Display final answer
    print("\n===== RAG ANSWER =====")
    print(answer)

    # 11. Display actual retrieved sources
    print("\n===== SOURCES USED =====")

    shown_sources = set()

    for chunk in retrieved_chunks:

        source = chunk["metadata"]["source"]
        page = chunk["metadata"]["page"]

        source_key = (source, page)

        if source_key not in shown_sources:

            print(f"- {source}, Page {page}")
            shown_sources.add(source_key)


if __name__ == "__main__":
    main()
