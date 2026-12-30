"""Le LLM (Groq) et le comptage des appels, des tokens et des attentes."""

import os
import time

from dotenv import load_dotenv
from groq import BadRequestError, RateLimitError
from langchain_groq import ChatGroq

load_dotenv()

MODELE = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

# Remis a zero avant chaque question (utile pour la comparaison)
compteur = {}


def remettre_compteur_a_zero():
    compteur.update(appels=0, tokens_entree=0, tokens_sortie=0, attente=0.0)


remettre_compteur_a_zero()


def creer_llm():
    options = {}
    if "gpt-oss" in MODELE:
        options["reasoning_effort"] = "low"  # moins de tokens

    return ChatGroq(
        model=MODELE, temperature=0, max_tokens=1500, max_retries=0, **options
    )


def appeler_llm(llm, messages, essais=5):
    """Appelle le LLM. Si la limite par minute est atteinte, attend puis reessaie."""

    for essai in range(1, essais + 1):
        try:
            reponse = llm.invoke(messages)

        except RateLimitError as erreur:
            attente = float(erreur.response.headers.get("retry-after", 10)) + 1
            # Attente longue = quota du jour epuise : inutile d'insister
            if attente > 65 or essai == essais:
                raise
            print(f"[Groq] limite par minute, attente de {attente:.0f} s")
            time.sleep(attente)
            compteur["attente"] += attente

        except BadRequestError as erreur:
            # Le LLM a mal ecrit son appel d'outil : on lui redemande
            if "tool" not in str(erreur) or essai >= 3:
                raise

        else:
            usage = reponse.usage_metadata or {}
            compteur["appels"] += 1
            compteur["tokens_entree"] += usage.get("input_tokens", 0)
            compteur["tokens_sortie"] += usage.get("output_tokens", 0)
            return reponse
