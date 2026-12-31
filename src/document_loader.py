
import fitz


def load_pdf(pdf_path):

    document = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text("text")

        if text.strip():

            pages.append({
                "text": text,
                "page": page_number
            })

    document.close()

    return pages


# Test the function
if __name__ == "__main__":

    pages = load_pdf("documents/lecture_01.pdf")

    print("Total extracted pages:", len(pages))

    for page in pages[:2]:

        print("\nPage:", page["page"])
        print(page["text"][:500])
