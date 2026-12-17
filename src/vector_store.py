import faiss
import json
from pathlib import Path


# Creation de l'index FAISS
def create_index(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


# Sauvegarde de l'index et des chunks
def save_index(index, chunks, folder="indexes"):

    Path(folder).mkdir(parents=True, exist_ok=True)

    faiss.write_index(
        index,
        str(Path(folder) / "index.faiss")
    )

    with open(
        Path(folder) / "chunks.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=4
        )


# Chargement de l'index et des chunks
def load_index(folder="indexes"):

    index = faiss.read_index(
        str(Path(folder) / "index.faiss")
    )

    with open(
        Path(folder) / "chunks.json",
        "r",
        encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    return index, chunks