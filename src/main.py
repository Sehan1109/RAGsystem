print("Welcome to RAG Development!")

name = "AI Knowledge Assistant"

print(f"Project Name: {name}")

print("Our RAG journey starts here!")


import fitz

# Step 1: Open PDF document
pdf_path = "documents/02.notes-1.pdf"

document = fitz.open(pdf_path)

# Step 2: Get total number of pages
print("Total Pages:", len(document))

# Step 3: Extract text from every page
all_text = ""

for page_number, page in enumerate(document, start=1):

    page_text = page.get_text()

    print(f"\nProcessing Page {page_number}")

    all_text += page_text + "\n"

# Step 4: Display extracted text
print("\n========== EXTRACTED TEXT ==========")

print(all_text)

# Step 5: Display total characters
print("\nTotal Characters:", len(all_text))
