"""Cree la base SQLite a partir de schema.sql et seed.sql.

Commande : python creer_base.py
"""

import sqlite3
from pathlib import Path

DOSSIER = Path(__file__).parent / "database"
BASE = DOSSIER / "uniguide.db"

BASE.unlink(missing_ok=True)  # repartir d'une base neuve

connexion = sqlite3.connect(BASE)
connexion.execute("PRAGMA foreign_keys = ON")
connexion.executescript((DOSSIER / "schema.sql").read_text(encoding="utf-8"))
connexion.executescript((DOSSIER / "seed.sql").read_text(encoding="utf-8"))

for table in ("etudiants", "unites_enseignement", "resultats"):
    nombre = connexion.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table} : {nombre} lignes")

connexion.commit()
connexion.close()
print("Base creee :", BASE)
