"""Tableaux et graphiques de la comparaison.

Commande : python graphiques.py
Entrees  : evaluation/resultats.json (mesures) et evaluation/notes.csv (notes)
Sorties  : evaluation/comparaison.md et deux images .png

Notes donnees en relisant les reponses :
exactitude et pertinence de 0 a 2, hallucination = oui / non
"""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOSSIER = Path("evaluation")
SYSTEMES = {"classique": "RAG classique", "agentique": "Agentic RAG"}
COULEURS = ["#2a78d6", "#eb6834"]
MESURES = {
    "exactitude": "Exactitude (/2)",
    "pertinence": "Pertinence (/2)",
    "hallucination": "Réponses avec hallucination",
    "temps": "Temps moyen (s)",
    "tokens": "Tokens moyens",
    "appels_llm": "Appels LLM moyens",
}

resultats = json.loads((DOSSIER / "resultats.json").read_text(encoding="utf-8"))
with open(DOSSIER / "notes.csv", encoding="utf-8-sig", newline="") as fichier:
    notes = {ligne["id"]: ligne for ligne in csv.DictReader(fichier, delimiter=";")}


def nombre(valeur):
    texte = f"{valeur:.0f}" if valeur >= 100 or valeur == int(valeur) else f"{valeur:.2f}"
    return texte.replace(".", ",")


def resumer(cles):
    """Moyennes d'un systeme sur une liste de questions."""
    def moyenne(valeurs):
        return sum(valeurs) / len(cles)

    r, n = [resultats[c] for c in cles], [notes[c] for c in cles]
    entree, sortie = sum(x["tokens_entree"] for x in r), sum(x["tokens_sortie"] for x in r)
    return {
        "exactitude": moyenne(float(x["exactitude"]) for x in n),
        "pertinence": moyenne(float(x["pertinence"]) for x in n),
        "hallucination": sum(x["hallucination"] == "oui" for x in n),
        "temps": moyenne(x["temps"] for x in r),
        "tokens": (entree + sortie) / len(cles),
        "appels_llm": moyenne(x["appels_llm"] for x in r),
        "entree": entree,
        "sortie": sortie,
    }


def comparer(titre, lettre, image):
    questions = sorted({c.split("-")[0] for c in resultats if c.startswith(lettre)})
    resumes = [resumer([f"{q}-{s}" for q in questions]) for s in SYSTEMES]

    lignes = [f"## {titre}", "", "| Mesure | RAG classique | Agentic RAG |", "|---|---:|---:|"]
    noms = {**MESURES, "entree": "Tokens d'entrée (total)", "sortie": "Tokens de sortie (total)"}
    for cle, nom in noms.items():
        lignes.append(f"| {nom} | {nombre(resumes[0][cle])} | {nombre(resumes[1][cle])} |")

    lignes += ["", "| Question | Système | Exactitude | Pertinence | Hallucination | Outils | Commentaire |",
               "|---|---|:---:|:---:|:---:|---|---|"]
    for q in questions:
        for s, nom in SYSTEMES.items():
            n, r = notes[f"{q}-{s}"], resultats[f"{q}-{s}"]
            lignes.append(
                f"| {q} : {r['question']} | {nom} | {n['exactitude']} | {n['pertinence']} "
                f"| {n['hallucination']} | {', '.join(r['outils']) or '-'} | {n['commentaire']} |"
            )

    figure, axes = plt.subplots(2, 3, figsize=(11, 6))
    for axe, (cle, nom) in zip(axes.flat, MESURES.items()):
        valeurs = [resume[cle] for resume in resumes]
        barres = axe.bar(list(SYSTEMES.values()), valeurs, width=0.5, color=COULEURS)
        axe.bar_label(barres, [nombre(v) for v in valeurs], padding=3)
        axe.set_title(nom, fontsize=11, loc="left")
        axe.set_ylim(0, 2.3 if "/2" in nom else max(valeurs + [1]) * 1.2)
        axe.set_yticks([])
        axe.spines[["top", "right", "left"]].set_visible(False)
    figure.suptitle(f"{titre} ({len(questions)} questions)", x=0.01, ha="left")
    figure.tight_layout()
    figure.savefig(DOSSIER / image, dpi=150)

    return "\n".join(lignes) + f"\n\n![{titre}]({image})\n"


modele = next(iter(resultats.values()))["modele"]
(DOSSIER / "comparaison.md").write_text("\n".join([
    "# RAG classique et Agentic RAG\n",
    f"Modèle des deux systèmes : `{modele}`. Le temps ne compte pas les attentes "
    "imposées par le quota Groq.\n",
    comparer("A. Sources identiques : documents uniquement", "D", "comparaison_documents.png"),
    comparer("B. Valeur ajoutée de SQL et du Web", "M", "comparaison_sources.png"),
]), encoding="utf-8")
print("Fichier cree : evaluation/comparaison.md")
