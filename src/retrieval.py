
# class Retriever:

#     def __init__(self, embedding_model, vector_db):

#         self.embedding_model = embedding_model

#         self.vector_db = vector_db

#     def retrieve(self, question, top_k=3):

#         # Convert question into embedding
#         question_embedding = (
#             self.embedding_model
#             .generate_query_embedding(question)
#         )

#         # Search vector database
#         results = self.vector_db.search(
#             query_embedding=question_embedding,
#             top_k=top_k
#         )

#         retrieved_chunks = []

#         if not results["documents"]:
#             return retrieved_chunks

#         for i, text in enumerate(results["documents"][0]):

#             retrieved_chunks.append({

#                 "text": text,

#                 "metadata": results["metadatas"][0][i],

#                 "distance": results["distances"][0][i]

#             })

#         return retrieved_chunks



from sentence_transformers import CrossEncoder


class Retriever:

    def __init__(self, embedding_model, vector_db):
        self.embedding_model = embedding_model
        self.vector_db = vector_db
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

    def retrieve(self, question, top_k=3):
        # 1. Get more candidates than we need
        results = self.vector_db.search(
            query_embedding=self.embedding_model.generate_query_embedding(question),
            top_k=max(10, top_k),
        )
        if not results["documents"]:
            return []

        chunks = [
            {"text": text, "metadata": meta, "distance": distance}
            for text, meta, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            )
        ]

        # 2. Score each (question, chunk) pair and keep the best
        scores = self.reranker.predict([(question, c["text"]) for c in chunks])
        ranked = sorted(zip(scores, chunks), key=lambda pair: pair[0], reverse=True)
        return [chunk for _, chunk in ranked[:top_k]]