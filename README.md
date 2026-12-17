# UniGuide RAG

## 1. Présentation du projet

UniGuide RAG est un assistant intelligent basé sur
l'architecture Retrieval-Augmented Generation (RAG).

Il permet de répondre aux questions relatives à la
réglementation universitaire tunisienne en exploitant
un corpus de documents officiels.

## 2. Objectifs

- Rechercher des informations dans des documents PDF.
- Générer des réponses basées sur les documents.
- Citer les sources et les numéros de pages.
- Refuser les questions hors contexte.
- Améliorer la recherche grâce au Hybrid Search.

## 3. Technologies utilisées

- Python
- PyMuPDF
- LangChain Text Splitters
- Sentence Transformers
- FAISS
- BM25
- Reciprocal Rank Fusion (RRF)
- Groq API
- Streamlit

## 4. Corpus documentaire

Le corpus contient trois documents officiels :

| Document | Nombre de pages |
|---|---:|
| loi_enseignement.pdf | 7 |
| evaluation_passage.pdf | 4 |
| regime_licence.pdf | 7 |
| Total | 18 |

Nombre de chunks : 129.

Taille des chunks : 800 caractères.

Chevauchement : 150 caractères.

## 5. Architecture RAG

1. Chargement des documents PDF.
2. Extraction et prétraitement du texte.
3. Découpage en chunks avec métadonnées.
4. Génération des embeddings.
5. Indexation et stockage avec FAISS.
6. Recherche hybride FAISS et BM25.
7. Enrichissement du contexte.
8. Génération de la réponse avec Groq.

## 6. Fonctionnalité avancée

La recherche hybride combine :

- La recherche sémantique avec FAISS.
- La recherche lexicale avec BM25.
- La fusion des classements avec RRF.

Les cinq meilleurs chunks sont sélectionnés par défaut.

Les chunks voisins sont ajoutés pour enrichir le contexte.

## 7. Modèles utilisés

Modèle d'embeddings :

paraphrase-multilingual-MiniLM-L12-v2

Dimension : 384.

Modèle de génération :

openai/gpt-oss-20b

Fournisseur : Groq.

## 8. Structure du projet

```text
UniGuideRAG/
├── data/
├── indexes/
│   ├── index.faiss
│   └── chunks.json
├── src/
│   ├── __init__.py
│   ├── loader.py
│   ├── preprocessing.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retrieval.py
│   ├── hybrid_search.py
│   ├── context.py
│   └── generator.py
├── app.py
├── main.py
├── run_tests.py
├── verify_corpus.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 9. Installation

Créer un environnement virtuel :

```bash
python -m venv venv
```

Activation sous Windows PowerShell :

```powershell
.\venv\Scripts\Activate.ps1
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Créer un fichier .env à partir de .env.example.

Ajouter une clé API Groq personnelle.

## 10. Exécution

Construire les index :

```bash
python main.py
```

Lancer l'application :

```bash
streamlit run app.py
```

Ouvrir dans le navigateur :

http://localhost:8501

## 11. Tests

```bash
python -X utf8 run_tests.py
```

Les cinq scénarios évalués sont :

- T1 : Question explicite.
- T2 : Question explicite.
- T3 : Question multi-passages.
- T4 : Reformulation.
- T5 : Information absente du corpus.

Les cinq scénarios ont produit les réponses attendues
sur plusieurs exécutions.

Une erreur de connexion à Groq a été observée lors
d'une exécution du test T4.

## 12. Fonctionnalités de l'interface

- Saisie des questions.
- Affichage des réponses.
- Affichage des sources et des pages.
- Diagnostic des chunks récupérés.
- Affichage des scores hybrides.
- Historique des conversations pendant la session.
- Suppression de l'historique.
- Refus des questions hors contexte.

## 13. Limites et perspectives

Certains chunks récupérés peuvent être non pertinents.

La génération dépend de la disponibilité de l'API Groq.

L'identification des citations dépend du format
de la réponse générée.

Une amélioration possible consiste à intégrer
un modèle de reranking et à améliorer le prétraitement.

## 14. Réalisé par

- Nom et prénom du premier étudiant
- Nom et prénom du deuxième étudiant

École Polytechnique de Sousse

Cycle ingénieur - Data Science

Année universitaire : 2026-2027