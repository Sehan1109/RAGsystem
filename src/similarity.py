
from sentence_transformers import SentenceTransformer
from sentence_transformers import util

# Load model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Sentences
sentence1 = "I love programming."
sentence2 = "I enjoy writing code."
sentence3 = "The weather is very cold."

# Generate embeddings
embedding1 = model.encode(sentence1)
embedding2 = model.encode(sentence2)
embedding3 = model.encode(sentence3)

# Calculate cosine similarity
similarity1 = util.cos_sim(embedding1, embedding2)
similarity2 = util.cos_sim(embedding1, embedding3)

print("Programming similarity:", similarity1.item())

print("Programming vs Weather:", similarity2.item())
