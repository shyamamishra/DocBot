
from pypdf import PdfReader


def extract_text(pdf_file):

    reader = PdfReader(pdf_file)

    # Check whether PDF is password protected
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception:
            raise ValueError(
                f"{pdf_file.name} is password protected."
            )

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():

            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


def split_text(pages, chunk_size=800, overlap=120):

    chunks = []

    for page in pages:

        text = page["text"]
        start = 0

        while start < len(text):

            chunk_text = text[start:start + chunk_size]

            if chunk_text.strip():

                chunks.append({
                    "page": page["page"],
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks
