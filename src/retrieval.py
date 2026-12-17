from src.embeddings import embed_query


def semantic_search(question, model, index, chunks,
                    top_k=5):

    if index.ntotal == 0:
        return []

    # Vectorisation de la question
    query_vector = embed_query(question, model)

    # Recherche des vecteurs similaires
    scores, indices = index.search(
        query_vector,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx < 0:
            continue

        chunk = chunks[int(idx)].copy()

        chunk["semantic_score"] = float(score)

        results.append(chunk)

    return results