from embeddings import EmbeddingModel
from vector_database import VectorDatabase
from retrieval import Retriever

# (question, a short phrase that the correct passage must contain)
TESTS = [
    ("What is data staging?", "temporary storage area"),
    ("What is staging compared to?", "waiting room"),
    ("How are errors and duplicates handled?", "removes duplicates"),
    ("What happens if a pipeline fails?", "re-processed from the staging area"),
    ("What is the order of steps in ETL?", "Extract → Stage → Transform → Load"),
]


def clean(text):
    return " ".join(text.lower().split())


retriever = Retriever(EmbeddingModel(), VectorDatabase())
top1 = top3 = 0

for question, phrase in TESTS:
    hits = retriever.retrieve(question, top_k=3)
    found = [clean(phrase) in clean(h["text"]) for h in hits]
    top1 += any(found[:1])
    top3 += any(found)
    rank = found.index(True) + 1 if any(found) else "not found"
    print(f"{question}  ->  rank: {rank}")

print(f"\nCorrect passage ranked first: {top1}/{len(TESTS)}")
print(f"Correct passage in top 3:     {top3}/{len(TESTS)}")