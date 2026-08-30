import os
from pypdf import PdfReader
from docx import Document


def extract_text(file_path):

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".pdf":

        reader = PdfReader(file_path)

        pages = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)

    elif extension == ".docx":

        document = Document(file_path)

        paragraphs = []

        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                paragraphs.append(
                    paragraph.text.strip()
                )

        return "\n".join(paragraphs)

    elif extension == ".txt":

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as f:

            return f.read()

    else:

        raise ValueError(
            "Unsupported file type"
        )


def chunk_text(
    text,
    chunk_size=500,
    overlap=100
):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(
            words[start:end]
        )

        if chunk.strip():

            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks