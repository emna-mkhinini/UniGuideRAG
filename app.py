"""Interface Streamlit. Commande : streamlit run app.py"""

import uuid

import streamlit as st
from groq import RateLimitError
from langgraph.errors import GraphRecursionError

from src.agent import creer_agent
from src.assistant import repondre_agentique, repondre_classique
from src.llm import MODELE
from src.tools import charger_ressources

st.set_page_config(page_title="UniGuide Agentic RAG", page_icon="🎓", layout="wide")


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
    tokens = resultat["tokens_entree"] + resultat["tokens_sortie"]
    st.caption(
        f"Outils : {', '.join(resultat['outils']) or 'aucun'} · "
        f"{resultat['temps']} s · {resultat['appels_llm']} appels LLM · {tokens} tokens"
    )
    if resultat["etapes"]:
        with st.expander("🔍 Étapes de l'agent"):
            for numero, etape in enumerate(resultat["etapes"], 1):
                st.markdown(f"**{numero}. {etape['outil']}**")
                st.json(etape["arguments"])
                st.text(etape["observation"])


with st.sidebar:
    st.title("🎓 UniGuide")
    mode = st.radio("Mode", ["Agentic RAG", "RAG classique"])
    st.markdown("**Sources :**\n- 📄 Documents (PDF)\n- 🗄️ SQL (données fictives)\n- 🌐 Web")
    st.caption(f"Modèle : {MODELE}")

    if st.button("➕ Nouvelle conversation"):
        del st.session_state.messages
        st.rerun()

st.title("🎓 UniGuide Agentic RAG")
st.info(
    "Exemples : « Quelles sont les conditions de passage en 2e année ? » · "
    "« Quelle est la moyenne de Sarra Mansouri ? » · "
    "« Quelles sont les actualités des universités tunisiennes ? »"
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["texte"])
        if "resultat" in message:
            afficher_details(message["resultat"])

question = st.chat_input("Posez votre question...")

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
