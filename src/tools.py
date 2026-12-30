"""Les trois outils de l'agent : Documents, SQL et Web."""

import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

from ddgs import DDGS
from ddgs.exceptions import DDGSException
from langchain_core.tools import tool

from src.context import build_context, expand_context
from src.embeddings import load_embedding_model
from src.guardrails import autoriser_lecture_seule, normaliser
from src.hybrid_search import create_bm25, hybrid_search
from src.vector_store import load_index

BASE = Path(__file__).parent.parent / "database" / "uniguide.db"
TOP_K = 3
MAX_LIGNES = 50


# ---------- 1. Documents (retriever du projet RAG precedent) ----------

@lru_cache(maxsize=1)
def charger_ressources():
    """Charge le modele et l'index une seule fois."""
    index, chunks = load_index()
    return load_embedding_model(), index, chunks, create_bm25(chunks)


def chercher_passages(question):
    """Recherche hybride + chunks voisins. Utilisee aussi par le RAG classique."""
    modele, index, chunks, bm25 = charger_ressources()
    resultats = hybrid_search(question, modele, index, chunks, bm25, top_k=TOP_K)
    contexte = build_context(expand_context(resultats, chunks, window=1))
    # Enlever "[Chunk 123]" : le LLM le prenait pour un article ou une page
    return re.sub(r"\[Chunk \d+\]\n", "", contexte)


@tool
def recherche_documents(question: str) -> str:
    """Cherche dans les textes officiels tunisiens (PDF) : règlement de la
    licence, conditions de passage, crédits, examens, évaluation.
    Retourne des passages avec leur fichier et leur page."""
    return chercher_passages(question)


# ---------- 2. SQL (le LLM ecrit lui-meme la requete) ----------

def ouvrir_base():
    """Ouvre la base en lecture seule."""
    connexion = sqlite3.connect(f"{BASE.as_uri()}?mode=ro", uri=True)
    connexion.row_factory = sqlite3.Row
    return connexion


@tool
def recherche_sql(requete_sql: str) -> str:
    """Exécute UNE requête SELECT (SQLite) sur la base des étudiants (données fictives).

    Tables :
    - etudiants(id_etudiant, nom, prenom, filiere, niveau)
      filiere = 'IoT' ou 'Genie Logiciel' ; niveau = 1 (1re année)
    - unites_enseignement(id_ue, nom_ue, credits, coefficient, semestre)
    - resultats(id_resultat, id_etudiant, id_ue, note)  -- note sur 20
    Clés étrangères : resultats.id_etudiant -> etudiants, resultats.id_ue -> unites_enseignement

    Calculs utiles :
    - moyenne = ROUND(SUM(note * coefficient) / SUM(coefficient), 2)
    - crédits validés = SUM(CASE WHEN note >= 10 THEN credits ELSE 0 END)
    Fais toujours les calculs dans la requête, jamais toi-même.
    Les textes sont enregistrés sans accents."""

    connexion = ouvrir_base()
    try:
        connexion.set_authorizer(autoriser_lecture_seule)
        lignes = connexion.execute(requete_sql).fetchmany(MAX_LIGNES)
    except sqlite3.Error as erreur:
        # L'agent lit ce message et peut corriger sa requete
        return f"Erreur SQL : {erreur}. Seul un SELECT sur les trois tables est autorisé."
    finally:
        connexion.close()

    if not lignes:
        return "Aucun résultat dans la base."
    return json.dumps([dict(ligne) for ligne in lignes], ensure_ascii=False)


# ---------- 3. Web (DuckDuckGo, sans cle API) ----------

def contient_un_etudiant(texte):
    """Vrai si le texte contient le nom complet d'un etudiant de la base."""
    texte = normaliser(texte)
    connexion = ouvrir_base()
    etudiants = connexion.execute("SELECT nom, prenom FROM etudiants").fetchall()
    connexion.close()
    return any(
        normaliser(e["nom"]) in texte and normaliser(e["prenom"]) in texte
        for e in etudiants
    )


@tool
def recherche_web(question: str, actualites: bool = False) -> str:
    """Cherche sur le Web des informations récentes ou externes sur les
    universités tunisiennes (inscriptions, dates, classements).
    Mettre actualites=True pour des nouvelles récentes.
    Retourne des titres, des URL et des extraits."""

    if contient_un_etudiant(question):
        return "Recherche refusée : ne pas envoyer le nom d'un étudiant sur le Web."

    pages, en_panne = [], False
    # Pour une actualite : d'abord les nouvelles du mois, puis le Web normal
    for type_recherche in (["news", "text"] if actualites else ["text"]):
        options = {"timelimit": "m"} if type_recherche == "news" else {}
        try:
            chercher = getattr(DDGS(), type_recherche)
            trouvees = chercher(question, region="fr-fr", max_results=10, **options)
            # Garder seulement les pages qui parlent de la Tunisie
            pages = [p for p in trouvees if "tunis" in normaliser(p["title"] + p["body"])][:4]
        except DDGSException:
            pass  # DuckDuckGo n'a rien trouve
        except Exception:
            en_panne = True
        if pages:
            break

    if not pages:
        return "Service Web indisponible." if en_panne else "Aucun résultat Web."

    return "\n\n".join(
        f"Titre : {page['title']}\n"
        f"URL : {page.get('url') or page.get('href')}\n"
        f"Date : {page['date'][:10] if page.get('date') else 'non indiquée'}\n"
        f"Extrait : {page['body'][:300]}"
        for page in pages
    )


OUTILS = [recherche_documents, recherche_sql, recherche_web]
