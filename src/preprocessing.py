import pymupdf
import re


# Extraction du texte
def extract_text(documents):

    pages = []

    for doc in documents:

        with pymupdf.open(doc["path"]) as pdf:

            for i, page in enumerate(pdf):

                middle = page.rect.width / 2

                left = pymupdf.Rect(
                    0, 0, middle, page.rect.height
                )

                right = pymupdf.Rect(
                    middle, 0,
                    page.rect.width, page.rect.height
                )

                text = (
                    page.get_text(clip=left, sort=True)
                    + "\n"
                    + page.get_text(clip=right, sort=True)
                )

                pages.append({
                    "source": doc["name"],
                    "page": i + 1,
                    "text": text
                })

    return pages


# Nettoyage du texte
def clean_text(text):

    text = re.sub(
        r"Journal Officiel de la République Tunisienne",
        "", text
    )

    text = re.sub(r"Page\s+\d+", "", text)

    text = re.sub(r"\s+", " ", text)

    text = text.strip()

    return text


# Prétraitement des pages
def preprocess_documents(pages):

    cleaned_pages = []

    for page in pages:

        cleaned = clean_text(page["text"])

        if cleaned:
            cleaned_pages.append({
                "source": page["source"],
                "page": page["page"],
                "text": cleaned
            })

    return cleaned_pages