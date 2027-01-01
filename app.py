"""Interface Streamlit. Commande : streamlit run app.py"""

import uuid

import streamlit as st
from groq import RateLimitError
from langgraph.errors import GraphRecursionError

from src.agent import creer_agent
from src.assistant import repondre_agentique, repondre_classique
from src.llm import MODELE
from src.tools import charger_ressources

st.set_page_config(page_title="UniGuide Agentic RAG", page_icon="🎓")

# Une couleur et une icone pour chaque outil de l'agent
BADGES = {
    "recherche_documents": ":blue-badge[:material/description: Documents]",
    "recherche_sql": ":green-badge[:material/database: SQL]",
    "recherche_web": ":orange-badge[:material/public: Web]",
}

EXEMPLES = [
    "Quelles sont les conditions de passage en 2e année ?",
    "Quelle est la moyenne de Sarra Mansouri ?",
    "Youssef Trabelsi peut-il passer en deuxième année selon ses résultats ?",
    "Quelles sont les actualités des universités tunisiennes ?",
]


@st.cache_resource(show_spinner="Chargement des ressources...")
def charger_agent():
    charger_ressources()
    return creer_agent()


agent = charger_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.conversation = str(uuid.uuid4())


def afficher_details(resultat):
    """Trace : outils utilises, observations, temps et tokens."""
    badges = " ".join(BADGES.get(outil, outil) for outil in resultat["outils"])
    st.markdown(f"**Outils utilisés :** {badges or 'aucun'}")

    temps, appels, tokens = st.columns(3)
    temps.metric("Temps", f"{resultat['temps']} s", border=True)
    appels.metric("Appels LLM", resultat["appels_llm"], border=True)
    tokens.metric("Tokens", resultat["tokens_entree"] + resultat["tokens_sortie"], border=True)

    if resultat["etapes"]:
        with st.expander("Étapes de l'agent", icon=":material/search:"):
            for numero, etape in enumerate(resultat["etapes"], 1):
                st.markdown(f"**{numero}.** {BADGES.get(etape['outil'], etape['outil'])}")
                st.json(etape["arguments"])
                st.text(etape["observation"])


with st.sidebar:
    st.title("🎓 UniGuide")
    mode = st.radio("Mode", ["Agentic RAG", "RAG classique"])
    if mode == "Agentic RAG":
        st.markdown("**Sources :** " + " ".join(BADGES.values()))
        st.caption("Les données SQL sont fictives.")
    else:
        st.markdown("**Source :** " + BADGES["recherche_documents"])
    st.caption(f"Modèle : {MODELE}")

    if st.button("Nouvelle conversation", icon=":material/add:", width="stretch"):
        del st.session_state.messages
        st.rerun()

st.title("🎓 UniGuide Agentic RAG")
st.caption("Votre assistant pour les études universitaires en Tunisie")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["texte"])
        if "resultat" in message:
            afficher_details(message["resultat"])

question = st.chat_input("Posez votre question...")

# Exemples cliquables, seulement au debut de la conversation
if not st.session_state.messages:
    zone = st.empty()
    exemple = zone.pills("Essayez un exemple :", EXEMPLES, key=st.session_state.conversation)
    question = question or exemple
    if question:
        zone.empty()

if question:
    st.session_state.messages.append({"role": "user", "texte": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Recherche en cours..."):
                if mode == "Agentic RAG":
                    resultat = repondre_agentique(
                        agent, question, st.session_state.conversation
                    )
                else:
                    resultat = repondre_classique(question)

            st.markdown(resultat["reponse"])
            afficher_details(resultat)
            st.session_state.messages.append({
                "role": "assistant", "texte": resultat["reponse"], "resultat": resultat
            })

        except RateLimitError:
            st.error("Quota Groq atteint. Réessayez plus tard.")
        except GraphRecursionError:
            st.error("Limite d'itérations atteinte. Reformulez la question.")
        except Exception as erreur:
            st.error(f"Une erreur est survenue : {type(erreur).__name__}")
