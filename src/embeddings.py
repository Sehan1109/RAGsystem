
# from sentence_transformers import SentenceTransformer

# # Step 1: Load embedding model
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # Step 2: Prepare text
# sentences = [
#     "I love programming.",
#     "I enjoy writing code.",
#     "The weather is very cold.",
#     "Python is a programming language."
# ]

# # Step 3: Generate embeddings
# embeddings = model.encode(sentences)

# # Step 4: Display results
# for i, embedding in enumerate(embeddings):

#     print(f"\nSentence {i + 1}: {sentences[i]}")

#     print("Embedding:", embedding)

#     print("Dimensions:", len(embedding))




from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(self):

        print("Loading embedding model...")

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Embedding model loaded!")

    def generate_embeddings(self, texts):

        embeddings = self.model.encode(
            texts,
            show_progress_bar=True
        )

        return embeddings.tolist()

    def generate_query_embedding(self, question):

        embedding = self.model.encode(question)

        return embedding.tolist()
