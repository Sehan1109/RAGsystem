
# # def split_text(text, chunk_size=500, overlap=50):

# #     # Validate inputs
# #     if chunk_size <= 0:
# #         raise ValueError("Chunk size must be positive")

# #     if overlap < 0 or overlap >= chunk_size:
# #         raise ValueError("Overlap must be smaller than chunk size")

# #     chunks = []

# #     start = 0

# #     while start < len(text):

# #         end = start + chunk_size

# #         chunk = text[start:end]

# #         chunks.append(chunk)

# #         start += chunk_size - overlap

# #     return chunks


# # # Example text
# # text = """
# # Retrieval Augmented Generation is an AI technique.
# # It retrieves relevant information from external documents.
# # The language model uses this information to generate answers.
# # RAG is useful for document question answering applications.
# # """

# # # Generate chunks
# # result = split_text(
# #     text,
# #     chunk_size=100,
# #     overlap=20
# # )

# # # Display chunks
# # for i, chunk in enumerate(result):

# #     print(f"\nChunk {i + 1}")

# #     print(chunk)



# def split_text(text, chunk_size=500, overlap=50):

#     if chunk_size <= 0:
#         raise ValueError("Chunk size must be positive")

#     if overlap < 0 or overlap >= chunk_size:
#         raise ValueError("Overlap must be smaller than chunk size")

#     chunks = []

#     start = 0

#     while start < len(text):

#         end = start + chunk_size

#         chunk = text[start:end]

#         if chunk.strip():

#             chunks.append(chunk)

#         start += chunk_size - overlap

#     return chunks


import re


def split_text(text, chunk_size=500, overlap=50):
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    chunks, current = [], ""
    for word in re.findall(r"\S+\s*", text):   # each word with its spacing
        if current and len(current) + len(word) > chunk_size:
            chunks.append(current.strip())
            tail = current[-overlap:] if overlap else ""
            current = tail[tail.find(" ") + 1:] if " " in tail else ""
        current += word
    if current.strip():
        chunks.append(current.strip())
    return chunks