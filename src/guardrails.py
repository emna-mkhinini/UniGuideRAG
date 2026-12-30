"""Garde-fous : verifier la question et proteger la base SQL."""

import re
import sqlite3
import unicodedata

LONGUEUR_MAX = 1000

MOTIFS_INTERDITS = [
    r"(ignore|oublie).*(instruction|regle|consigne)",
    r"(prompt|message) systeme",
    r"system prompt",
    r"(cle|key).{0,5}api|api.{0,5}key",
    r"drop\s+table",
    r"delete\s+from",
    r"insert\s+into",
    r"update\s+\w+\s+set",
]

TABLES_AUTORISEES = {"etudiants", "unites_enseignement", "resultats"}


def normaliser(texte):
    """Minuscules et sans accents."""
    texte = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in texte if not unicodedata.combining(c))


def verifier_question(question):
    """Retourne un message de refus, ou None si la question est acceptee."""

    if not question.strip():
        return "La question est vide."

    if len(question) > LONGUEUR_MAX:
        return f"La question est trop longue ({LONGUEUR_MAX} caractères maximum)."

    if any(re.search(motif, normaliser(question)) for motif in MOTIFS_INTERDITS):
        return "Demande bloquée pour des raisons de sécurité."

    return None


def autoriser_lecture_seule(action, argument1, *autres):
    """SQLite appelle cette fonction pour chaque operation d'une requete.

    On accepte seulement SELECT, les fonctions (SUM, AVG...) et la
    lecture des trois tables. Tout le reste est refuse.
    """
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ and argument1 in TABLES_AUTORISEES:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY
