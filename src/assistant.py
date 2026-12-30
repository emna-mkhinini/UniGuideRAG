"""Deux fonctions pour repondre : une classique et une agentique.

L'interface, les tests et la comparaison utilisent ces memes fonctions.
"""

import json
import time
from datetime import datetime
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.agent import messages_du_tour
from src.context import build_prompt
from src.llm import MODELE, appeler_llm, compteur, creer_llm, remettre_compteur_a_zero
from src.tools import chercher_passages

TRACES = Path(__file__).parent.parent / "logs" / "traces.jsonl"


def mesurer(debut):
    """Temps (sans les attentes de quota), appels au LLM et tokens."""
    return {
        "temps": round(time.perf_counter() - debut - compteur["attente"], 2),
        "appels_llm": compteur["appels"],
        "tokens_entree": compteur["tokens_entree"],
        "tokens_sortie": compteur["tokens_sortie"],
    }


def repondre_classique(question):
    """RAG classique : une recherche, un prompt, une reponse."""
    remettre_compteur_a_zero()
    debut = time.perf_counter()
    prompt = build_prompt(question, chercher_passages(question))
    reponse = appeler_llm(creer_llm(), [HumanMessage(prompt)]).content
    return {"reponse": reponse, "etapes": [], "outils": [], **mesurer(debut)}


def repondre_agentique(agent, question, conversation):
    """Agentic RAG. "conversation" identifie la memoire a utiliser."""
    remettre_compteur_a_zero()
    debut = time.perf_counter()
    etat = agent.invoke(
        {"messages": [HumanMessage(question)]},
        config={"configurable": {"thread_id": conversation}, "recursion_limit": 25},
    )
    _, tour = messages_du_tour(etat["messages"])

    # Trace : chaque action (appel d'outil) avec son observation (resultat)
    observations = {m.tool_call_id: m.content for m in tour if isinstance(m, ToolMessage)}
    etapes = [
        {
            "outil": appel["name"],
            "arguments": appel["args"],
            "observation": observations.get(appel["id"], ""),
        }
        for m in tour if isinstance(m, AIMessage)
        for appel in m.tool_calls
    ]
    resultat = {
        "reponse": tour[-1].content,
        "etapes": etapes,
        "outils": sorted({etape["outil"] for etape in etapes}),
        "corrections": etat["corrections"],
        **mesurer(debut),
    }

    TRACES.parent.mkdir(exist_ok=True)
    with open(TRACES, "a", encoding="utf-8") as fichier:
        ligne = {
            "date": datetime.now().isoformat(timespec="seconds"),
            "conversation": conversation, "modele": MODELE,
            "question": question, **resultat,
        }
        fichier.write(json.dumps(ligne, ensure_ascii=False) + "\n")

    return resultat
