
class Retriever:

    def __init__(self, embedding_model, vector_db):

        self.embedding_model = embedding_model

        self.vector_db = vector_db

    def retrieve(self, question, top_k=3):

        # Convert question into embedding
        question_embedding = (
            self.embedding_model
            .generate_query_embedding(question)
        )

        # Search vector database
        results = self.vector_db.search(
            query_embedding=question_embedding,
            top_k=top_k
        )

        retrieved_chunks = []

        if not results["documents"]:
            return retrieved_chunks

        for i, text in enumerate(results["documents"][0]):

            retrieved_chunks.append({

                "text": text,

                "metadata": results["metadatas"][0][i],

                "distance": results["distances"][0][i]

            })

        return retrieved_chunks
