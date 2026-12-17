from sentence_transformers import SentenceTransformer
import numpy as np


# Chargement du modele
def load_embedding_model():

    model = SentenceTransformer(
        "paraphrase-multilingual-MiniLM-L12-v2"
    )

    return model


# Vectorisation des chunks
def generate_embeddings(chunks, model):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return np.asarray(embeddings, dtype="float32")


# Vectorisation d'une question
def embed_query(question, model):

    embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return np.asarray(embedding, dtype="float32")