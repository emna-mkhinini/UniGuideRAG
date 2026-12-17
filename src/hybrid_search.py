import re
import numpy as np

from rank_bm25 import BM25Okapi
from src.retrieval import semantic_search
import unicodedata

# Tokenisation du texte
def tokenize(text):

    stop_words = {
        "le", "la", "les", "un", "une",
        "des", "du", "de", "d", "l",
        "en", "et", "ou", "au", "aux",
        "pour", "par", "dans", "sur",
        "ce", "ces", "cette", "est",
        "sont", "que", "qui", "quel",
        "quelle", "quels", "quelles"
    }

    text = text.lower()

    # Suppression des accents
    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    # Extraction des mots
    tokens = re.findall(r"\w+", text)

    # Suppression des mots vides
    return [
        token for token in tokens
        if token not in stop_words
    ]

# Creation de l'index BM25
def create_bm25(chunks):

    tokenized_chunks = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)


# Recherche lexicale
def lexical_search(question, bm25, chunks,
                   top_k=5):

    tokens = tokenize(question)

    scores = bm25.get_scores(tokens)

    indices = np.argsort(scores)[::-1]

    results = []

    for idx in indices[:top_k]:

        if scores[idx] <= 0:
            continue

        chunk = chunks[int(idx)].copy()

        chunk["bm25_score"] = float(scores[idx])

        results.append(chunk)

    return results


# Fusion des recherches avec RRF
def hybrid_search(question, model, index,
                  chunks, bm25, top_k=5,
                  candidate_k=10, rrf_k=60):

    semantic_results = semantic_search(
        question, model, index, chunks,
        top_k=candidate_k
    )

    lexical_results = lexical_search(
        question, bm25, chunks,
        top_k=candidate_k
    )

    fused = {}

    for results in [semantic_results,
                    lexical_results]:

        for rank, chunk in enumerate(results, 1):

            chunk_id = chunk["chunk_id"]

            if chunk_id not in fused:

                fused[chunk_id] = chunk.copy()

                fused[chunk_id]["hybrid_score"] = 0.0

            else:

                fused[chunk_id].update(chunk)

            fused[chunk_id]["hybrid_score"] += (
                1 / (rrf_k + rank)
            )

    final_results = sorted(
        fused.values(),
        key=lambda x: x["hybrid_score"],
        reverse=True
    )

    return final_results[:top_k]