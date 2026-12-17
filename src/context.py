# Enrichissement avec les chunks voisins
def expand_context(results, all_chunks, window=1):

    chunks_by_id = {
        chunk["chunk_id"]: chunk
        for chunk in all_chunks
    }

    selected = {}

    for result in results:

        chunk_id = result["chunk_id"]

        for offset in range(-window, window + 1):

            neighbor_id = chunk_id + offset

            neighbor = chunks_by_id.get(neighbor_id)

            if neighbor is not None:

                # Ne pas melanger les documents
                if neighbor["source"] == result["source"]:

                    selected[neighbor_id] = neighbor

    return sorted(
        selected.values(),
        key=lambda x: x["chunk_id"]
    )


# Construction du contexte textuel
def build_context(chunks):

    passages = []

    for chunk in chunks:

        passage = (
            f"[Chunk {chunk['chunk_id']}]\n"
            f"Source : {chunk['source']}\n"
            f"Page : {chunk['page']}\n"
            f"Contenu : {chunk['text']}\n"
        )

        passages.append(passage)

    return "\n-------------------\n".join(passages)


# Construction du prompt
def build_prompt(question, context):

    return f"""
Tu es UniGuide, un assistant specialise
dans la reglementation universitaire tunisienne.

Regles obligatoires :

1. Reponds uniquement a partir du contexte fourni.
2. N'invente aucune information.
3. Cite le nom du document et le numero de page.
4. Reponds clairement en francais.
5. Si le contexte est insuffisant, reponds :
   "Les documents disponibles ne contiennent pas
   suffisamment d'informations pour repondre
   a cette question."

CONTEXTE :
{context}

QUESTION :
{question}

REPONSE :
"""