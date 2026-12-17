import streamlit as st
import re

from src.embeddings import load_embedding_model
from src.vector_store import load_index
from src.hybrid_search import create_bm25, hybrid_search
from src.context import expand_context, build_context, build_prompt
from src.generator import generate_answer, MODEL_NAME


# 1. Configuration de la page

st.set_page_config(
    page_title="UniGuide RAG",
    page_icon="🎓",
    layout="wide"
)


# 2. Chargement des ressources

@st.cache_resource
def load_resources():

    model = load_embedding_model()

    index, chunks = load_index()

    bm25 = create_bm25(chunks)

    return model, index, chunks, bm25


with st.spinner("Chargement des ressources..."):
    model, index, chunks, bm25 = load_resources()


# 3. Initialisation de l'historique

if "messages" not in st.session_state:
    st.session_state.messages = []


# 4. Barre latérale

with st.sidebar:

    st.title("🎓 UniGuide RAG")

    st.write("Assistant universitaire intelligent")

    st.divider()

    st.subheader("Configuration")

    st.write("**LLM :**", MODEL_NAME)

    st.write("**Retrieval :** FAISS + BM25")

    st.write("**Fusion :** RRF")

    top_k = st.slider(
        "Nombre de chunks récupérés",
        min_value=1,
        max_value=10,
        value=5
    )

    st.divider()

    st.subheader("Corpus documentaire")

    documents = sorted({
        chunk["source"] for chunk in chunks
    })

    st.metric("Documents", len(documents))

    st.metric("Chunks", len(chunks))

    st.metric("Dimension", index.d)

    for document in documents:
        st.write("📄", document)

    st.divider()

    if st.button("🗑️ Effacer l'historique"):

        st.session_state.messages = []

        st.rerun()


# 5. Titre principal

st.title("🎓 UniGuide RAG")

st.subheader(
    "Assistant de réglementation universitaire tunisienne"
)

st.info(
    "Posez une question sur les études, "
    "les examens, les crédits ou les conditions de passage."
)


# 6. Identification des sources citées

def get_cited_sources(answer, context_chunks):

    sources = []

    for chunk in context_chunks:

        source = chunk["source"]
        page = chunk["page"]

        filename = re.escape(source)

        page_pattern = (
            r"page\s+" + str(page) + r"\b"
        )

        # Exemple : regime_licence.pdf, page 6
        pattern1 = (
            filename + r"[^\n]{0,60}?" + page_pattern
        )

        # Exemple : page 6 du document regime_licence.pdf
        pattern2 = (
            page_pattern + r"[^\n]{0,60}?" + filename
        )

        if (
            re.search(pattern1, answer, re.IGNORECASE)
            or re.search(pattern2, answer, re.IGNORECASE)
        ):

            item = {
                "source": source,
                "page": page
            }

            if item not in sources:
                sources.append(item)

    return sources


# 7. Affichage des sources et du diagnostic

def display_details(message):

    sources = message.get("sources", [])

    if sources:

        st.markdown("### 📚 Sources citées")

        for source in sources:

            st.write(
                f"📄 {source['source']} "
                f"— Page {source['page']}"
            )

    else:

        st.caption(
            "Aucune source identifiée dans la réponse."
        )

    results = message.get("results", [])

    if results:

        with st.expander("🔍 Diagnostic du retrieval"):

            st.write(
                "Nombre de chunks récupérés :",
                len(results)
            )

            for rank, chunk in enumerate(results, 1):

                st.markdown(
                    f"**Rang {rank} — "
                    f"Chunk {chunk['chunk_id']}**"
                )

                st.write("Source :", chunk["source"])

                st.write("Page :", chunk["page"])

                st.write(
                    "Score hybride :",
                    round(chunk["hybrid_score"], 6)
                )

                st.write(chunk["text"])

                st.divider()

        with st.expander("📑 Contexte enrichi"):

            expanded = message.get("expanded", [])

            st.write(
                "Nombre de chunks après enrichissement :",
                len(expanded)
            )

            for chunk in expanded:

                st.write(
                    f"Chunk {chunk['chunk_id']} | "
                    f"{chunk['source']} | "
                    f"Page {chunk['page']}"
                )


# 8. Affichage de l'historique

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_details(message)


# 9. Saisie de la question

question = st.chat_input(
    "Posez votre question..."
)


# 10. Pipeline RAG

if question and question.strip():

    question = question.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Recherche et génération..."):

            try:

                # Retrieval hybride

                results = hybrid_search(
                    question,
                    model,
                    index,
                    chunks,
                    bm25,
                    top_k=top_k
                )

                # Enrichissement du contexte

                expanded_chunks = expand_context(
                    results,
                    chunks,
                    window=1
                )

                context = build_context(
                    expanded_chunks
                )

                # Construction du prompt

                prompt = build_prompt(
                    question,
                    context
                )

                # Génération de la réponse

                answer = generate_answer(prompt)

                # Identification des sources

                sources = get_cited_sources(
                    answer,
                    expanded_chunks
                )

                # Sauvegarde dans l'historique

                message = {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "results": results,
                    "expanded": expanded_chunks
                }

                st.session_state.messages.append(
                    message
                )

                st.markdown(answer)

                display_details(message)

            except Exception as error:

                st.error(
                    f"Erreur lors du traitement : {error}"
                )