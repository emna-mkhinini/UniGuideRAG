import sys
from pathlib import Path

# Ensure the project root is importable when this file is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.loader import load_documents
from src.chunking import create_chunks
documents = load_documents()
from src.loader import load_documents
from src.preprocessing import (
    extract_text,
    preprocess_documents
)
from src.generator import generate_answer, MODEL_NAME
from src.context import (
    expand_context,
    build_context,
    build_prompt
)
from src.embeddings import (
    load_embedding_model,
    generate_embeddings
)
from src.vector_store import (
    create_index,
    save_index,
   
    load_index
)
from src.retrieval import semantic_search

from src.hybrid_search import (
    create_bm25,
    lexical_search,
    hybrid_search
)
print("CORPUS DOCUMENTAIRE ")

total_pages = 0

for doc in documents:

    print("Document :", doc["name"])
    print("Chemin :", doc["path"])
    print("Nombre de pages :", doc["pages"])
    print("------------------------------")

    total_pages += doc["pages"]

print("Nombre de documents :", len(documents))
print("Total des pages :", total_pages)

# Etape 1 : Loading
documents = load_documents()

print("===== LOADING =====")

for doc in documents:
    print(doc["name"], "-", doc["pages"], "pages")

print("Nombre de documents :", len(documents))
print("Total des pages :", sum(
    doc["pages"] for doc in documents
))

# Etape 2 : Parsing
pages = extract_text(documents)

print("\n===== PARSING =====")
print("Nombre de pages extraites :", len(pages))

# Etape 3 : Preprocessing
cleaned_pages = preprocess_documents(pages)

print("\n===== PREPROCESSING =====")
print("Nombre de pages nettoyees :", len(cleaned_pages))

if cleaned_pages:

    print("\nSource :", cleaned_pages[0]["source"])
    print("Page :", cleaned_pages[0]["page"])

    print("\nExtrait du texte nettoye :")
    print(cleaned_pages[0]["text"][:800])
    # Etape 4 : Chunking
chunks = create_chunks(cleaned_pages)

print("\n===== CHUNKING =====")

print("Taille maximale :", 800)
print("Overlap :", 150)
print("Nombre total de chunks :", len(chunks))

# Afficher les deux premiers chunks
for chunk in chunks[:2]:

    print("\n-----------------------------")
    print("Chunk ID :", chunk["chunk_id"])
    print("Source :", chunk["source"])
    print("Page :", chunk["page"])
    print("Position :", chunk["chunk_index"])
    print("Taille :", len(chunk["text"]))
    print("Texte :", chunk["text"])
    # Etape 5 : Embeddings

print("\n===== EMBEDDINGS =====")

model = load_embedding_model()

embeddings = generate_embeddings(chunks, model)

print("\nModele : paraphrase-multilingual-MiniLM-L12-v2")

print("Nombre de chunks :", len(chunks))

print("Nombre de vecteurs :", embeddings.shape[0])

print("Dimension des vecteurs :", embeddings.shape[1])

print("Forme de la matrice :", embeddings.shape)

print("Type des donnees :", embeddings.dtype)

print("\nPremier vecteur (10 premieres valeurs) :")
print(embeddings[0][:10])
# Indexation et stockage

print("\n===== INDEXATION FAISS =====")

index = create_index(embeddings)

print("Vector store : FAISS")
print("Type d'index : IndexFlatIP")
print("Dimension :", index.d)
print("Nombre de vecteurs indexes :", index.ntotal)

# Sauvegarde
save_index(index, chunks)

print("\nSauvegarde terminee !")
print("Fichier : indexes/index.faiss")
print("Fichier : indexes/chunks.json")

# Verification du chargement
loaded_index, loaded_chunks = load_index()

print("\n===== VERIFICATION DU STOCKAGE =====")

print("Vecteurs charges :", loaded_index.ntotal)
print("Chunks charges :", len(loaded_chunks))

if loaded_index.ntotal == len(loaded_chunks) == len(chunks):
    print("Indexation et stockage reussis !")
else:
    print("Erreur de stockage !")

# Etape Retrieval

print("\n===== RETRIEVAL =====")

bm25 = create_bm25(loaded_chunks)

question = (
    "Quelles sont les conditions de passage "
    "en deuxième année de licence ?"
)

print("Question :", question)

# Recherche semantique
semantic_results = semantic_search(
    question,
    model,
    loaded_index,
    loaded_chunks,
    top_k=5
)

print("\n===== RECHERCHE FAISS =====")

for i, result in enumerate(semantic_results, 1):

    print("\nRang :", i)
    print("Chunk ID :", result["chunk_id"])
    print("Source :", result["source"])
    print("Page :", result["page"])
    print("Score :", result["semantic_score"])


# Recherche lexicale
lexical_results = lexical_search(
    question,
    bm25,
    loaded_chunks,
    top_k=5
)

print("\n===== RECHERCHE BM25 =====")

for i, result in enumerate(lexical_results, 1):

    print("\nRang :", i)
    print("Chunk ID :", result["chunk_id"])
    print("Source :", result["source"])
    print("Page :", result["page"])
    print("Score :", result["bm25_score"])


# Recherche hybride
results = hybrid_search(
    question,
    model,
    loaded_index,
    loaded_chunks,
    bm25,
    top_k=5
)

print("\n===== HYBRID SEARCH =====")
print("Nombre de resultats :", len(results))

for i, result in enumerate(results, 1):

    print("\n-----------------------------")
    print("Rang :", i)
    print("Chunk ID :", result["chunk_id"])
    print("Source :", result["source"])
    print("Page :", result["page"])

    print(
        "Score hybride :",
        round(result["hybrid_score"], 6)
    )

    print("Texte :", result["text"])
    # Etape Context Augmentation

print("\n===== CONTEXT AUGMENTATION =====")

expanded_chunks = expand_context(
    results,
    loaded_chunks,
    window=1
)

context = build_context(expanded_chunks)

prompt = build_prompt(question, context)

print("Nombre de chunks initiaux :", len(results))

print("Nombre de chunks apres enrichissement :",
      len(expanded_chunks))

print("\nChunks utilises dans le contexte :")

for chunk in expanded_chunks:

    print(
        "Chunk :", chunk["chunk_id"],
        "| Source :", chunk["source"],
        "| Page :", chunk["page"]
    )

print("\nTaille du contexte :", len(context),
      "caracteres")

print("\n===== PROMPT FINAL =====")

print(prompt)
# Etape Answer Generation

print("\n===== ANSWER GENERATION =====")

print("Fournisseur : Groq")
print("Modele :", MODEL_NAME)

print("\nQuestion :", question)

answer = generate_answer(prompt)

print("\n===== REPONSE FINALE =====")

print(answer)