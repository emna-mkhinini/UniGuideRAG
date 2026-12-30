"""Compare le RAG classique et l'Agentic RAG sur les memes questions.

Commande : python evaluation.py
Resultats : evaluation/resultats.json
Si le quota Groq s'arrete, relancer : les questions deja faites sont gardees.
"""

import json
import uuid
from pathlib import Path

from groq import RateLimitError

from src.agent import creer_agent
from src.assistant import repondre_agentique, repondre_classique
from src.llm import MODELE
from src.tools import charger_ressources, recherche_documents

FICHIER = Path("evaluation/resultats.json")

# Partie A : les deux systemes ont seulement les documents
QUESTIONS_DOCUMENTS = {
    "D1": "Quelles sont les conditions de passage en deuxième année de licence ?",
    "D2": "Quels sont les pourcentages des devoirs surveillés et des autres épreuves dans le régime exclusivement basé sur le contrôle continu ?",
    "D3": "Quelles sont les formes de formation en licence et quelles sont les conditions de passage en deuxième année ?",
    "D4": "Est-ce que je peux passer en deuxième année de licence avec seulement 45 crédits ?",
    "D5": "Quel est le mot de passe du réseau Wi-Fi de la bibliothèque universitaire de Sousse ?",
}

# Partie B : l'agent a aussi SQL et le Web
QUESTIONS_TOUTES_SOURCES = {
    "M1": "Combien d'étudiants sont inscrits en IoT ?",
    "M2": "Quel étudiant a la meilleure moyenne et quelle est cette moyenne ?",
    "M3": "Quelles sont les actualités récentes des universités tunisiennes ?",
    "M4": "Youssef Trabelsi peut-il passer en deuxième année selon ses résultats ?",
    "M5": "Donne le nombre d'étudiants en IoT, les conditions de passage en deuxième année et une actualité universitaire tunisienne récente.",
}

resultats = json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else {}


def executer(cle, repondre, question):
    if cle in resultats:
        return
    resultats[cle] = {"question": question, "modele": MODELE, **repondre(question)}
    FICHIER.parent.mkdir(exist_ok=True)
    FICHIER.write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")
    r = resultats[cle]
    print(f"{cle} : {r['temps']} s, {r['appels_llm']} appels, "
          f"{r['tokens_entree'] + r['tokens_sortie']} tokens, outils {r['outils']}")


def agentique(agent):
    # Une nouvelle conversation par question : pas de memoire entre les questions
    return lambda question: repondre_agentique(agent, question, str(uuid.uuid4()))


charger_ressources()[0].encode(["test"])  # chargement hors mesure du temps

try:
    agent_documents = creer_agent([recherche_documents])
    for cle, question in QUESTIONS_DOCUMENTS.items():
        executer(f"{cle}-classique", repondre_classique, question)
        executer(f"{cle}-agentique", agentique(agent_documents), question)

    agent_complet = creer_agent()
    for cle, question in QUESTIONS_TOUTES_SOURCES.items():
        executer(f"{cle}-classique", repondre_classique, question)
        executer(f"{cle}-agentique", agentique(agent_complet), question)

    print("Evaluation terminee.")

except RateLimitError:
    print("Quota Groq du jour atteint. Relancer la meme commande plus tard.")
