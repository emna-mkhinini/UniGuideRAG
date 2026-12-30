# UniGuide Agentic RAG

Assistant sur les études universitaires en Tunisie. Un agent choisit lui-même
où chercher : dans les documents, dans la base SQL ou sur le Web.

Réalisé par **Emna Mkhinini** et **Ines Hmila**.

## Architecture : un agent, trois outils

```text
question -> garde_fous -> agent <-> outils (Documents, SQL, Web)
                            |
                        reflection -> réponse
                            |
                 à corriger ? retour à l'agent
```

| Outil | Source | Technique |
|---|---|---|
| `recherche_documents` | 3 PDF officiels (18 pages, 129 chunks) | FAISS + BM25 + RRF (projet précédent) |
| `recherche_sql` | SQLite, 3 tables, **données fictives** | Le LLM écrit la requête SELECT |
| `recherche_web` | DuckDuckGo | Titres, URL, dates et extraits |

## Installation

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copier `.env.example` vers `.env` et écrire sa clé Groq (gratuite sur
https://console.groq.com). La recherche Web ne demande pas de clé.

La base et l'index sont déjà fournis. Pour les recréer :

```powershell
python creer_base.py
python main.py
```

## Utilisation

```powershell
streamlit run app.py
```

L'ancienne interface du RAG classique reste disponible :
`streamlit run app_classique.py`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | Interface |
| `src/agent.py` | Graphe LangGraph : garde-fous, agent, outils, reflection, mémoire |
| `src/tools.py` | Les trois outils |
| `src/guardrails.py` | Vérification des questions, SQL en lecture seule |
| `src/llm.py` | Connexion à Groq, comptage des tokens |
| `src/assistant.py` | Répondre en mode classique ou agentique, traces |
| `database/` | `schema.sql`, `seed.sql` et la base `uniguide.db` |
| autres fichiers de `src/` | RAG du projet précédent |

Chaque question est enregistrée dans `logs/traces.jsonl` : outils appelés,
arguments, observations, temps et tokens.

## Bonus : serveur MCP

`serveur_mcp.py` expose l'outil `recherche_sql` avec le protocole MCP. Une
application compatible peut l'utiliser, toujours en lecture seule. C'est elle
qui lance le serveur, avec ce type de configuration (adapter les chemins) :

```json
{
  "mcpServers": {
    "uniguide": {
      "command": "C:/chemin/UniGuideRAG/venv/Scripts/python.exe",
      "args": ["C:/chemin/UniGuideRAG/serveur_mcp.py"]
    }
  }
}
```

## Tests et comparaison

| Commande | Rôle | Appelle Groq |
|---|---|:---:|
| `python test_gardefous.py` | Garde-fous et base SQL | non |
| `python test_mcp.py` | Serveur MCP, avec un petit client | non |
| `python test_agent.py` | Les tests fonctionnels du cahier des charges | oui |
| `python evaluation.py` | Pose les mêmes questions aux deux systèmes | oui |
| `python graphiques.py` | Tableaux et graphiques | non |

Résultats : [tests fonctionnels](evaluation/tests_fonctionnels.md) et
[comparaison](evaluation/comparaison.md).

Les mesures finales utilisent `qwen/qwen3.8-27b`. Pour choisir ce modèle sans
modifier `.env` : `$env:GROQ_MODEL = "qwen/qwen3.8-27b"`.

`evaluation.py` garde les réponses déjà obtenues. Pour tout refaire, supprimer
`evaluation/resultats.json`, puis relire les nouvelles réponses et mettre à
jour `evaluation/notes.csv`.
