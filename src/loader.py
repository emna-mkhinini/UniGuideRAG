import pymupdf
from pathlib import Path


def load_documents(folder_path="data"):

    documents = []

    pdf_files = sorted(Path(folder_path).glob("*.pdf"))

    for file in pdf_files:

        with pymupdf.open(file) as pdf:

            documents.append({
                "name": file.name,
                "path": str(file),
                "pages": len(pdf)
            })

    return documents