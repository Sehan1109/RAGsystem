
# # import chromadb

# # # Step 1: Create a persistent database
# # client = chromadb.PersistentClient(
# #     path="./vector_db"
# # )

# # # Step 2: Create or access a collection
# # collection = client.get_or_create_collection(
# #     name="university_lectures"
# # )

# # # Step 3: Check collection information
# # print("Collection created successfully!")

# # print("Collection name:", collection.name)

# # print("Number of stored documents:", collection.count())


# import chromadb
# from sentence_transformers import SentenceTransformer

# # Step 1: Load embedding model
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # Step 2: Create ChromaDB client
# client = chromadb.PersistentClient(
#     path="./vector_db"
# )

# # Step 3: Create collection
# collection = client.get_or_create_collection(
#     name="university_lectures"
# )

# # Step 4: Prepare text chunks
# documents = [
#     "Machine learning allows computers to learn from data.",
#     "Deep learning uses neural networks.",
#     "Python is a popular programming language.",
#     "Artificial intelligence enables machines to perform intelligent tasks."
# ]

# # Step 5: Generate embeddings
# embeddings = model.encode(documents).tolist()

# # Step 6: Store documents and embeddings
# collection.upsert(
#     ids=["chunk_1", "chunk_2", "chunk_3", "chunk_4"],
#     documents=documents,
#     embeddings=embeddings
# )

# # Step 7: Display database information
# print("Documents stored successfully!")

# print("Total documents:", collection.count())


# # Step 8: Prepare user question
# question = "How can computers learn from information?"

# # Step 9: Generate question embedding
# question_embedding = model.encode(question).tolist()

# # Step 10: Search vector database
# results = collection.query(
#     query_embeddings=[question_embedding],
#     n_results=2
# )

# # Step 11: Display search results
# print("\n========== SEARCH RESULTS ==========")

# for i, document in enumerate(results["documents"][0]):

#     print(f"\nResult {i + 1}")

#     print("Document:", document)

#     print(
#         "Distance:",
#         results["distances"][0][i]
#     )



import chromadb


class VectorDatabase:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path="./vector_db"
        )

        self.collection = (
            self.client.get_or_create_collection(
                name="lecture_documents_v1",
                metadata={"hnsw:space": "cosine"}
            )
        )

    def add_chunks(self, chunks, embeddings):

        ids = [chunk["id"] for chunk in chunks]

        documents = [
            chunk["text"] for chunk in chunks
        ]

        metadatas = [
            chunk["metadata"] for chunk in chunks
        ]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Stored {len(chunks)} chunks!")

    def search(self, query_embedding, top_k=3):

        if self.collection.count() == 0:
            return {"documents": [], "metadatas": [], "distances": []}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(
                top_k,
                self.collection.count()
            ),
            include=["documents", "metadatas", "distances"]
        )

        return results

    def list_sources(self):
        metadatas = self.collection.get(include=["metadatas"])["metadatas"]
        return sorted({m["source"] for m in metadatas if m and "source" in m})

    def delete_source(self, source):
        self.collection.delete(where={"source": source})
