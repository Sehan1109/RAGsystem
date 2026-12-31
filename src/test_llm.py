
from llm import LocalLLM

llm = LocalLLM()

question = "What is artificial intelligence?"

context = """
Artificial Intelligence (AI) is a field of computer science
that focuses on developing machines that can perform tasks
that normally require human intelligence.
"""

answer = llm.generate_answer(question, context)

print("\n===== AI ANSWER =====")
print(answer)
