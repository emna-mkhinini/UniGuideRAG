
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
from src.embeddings import load_embedding_model
from src.vector_store import load_index
from src.hybrid_search import create_bm25, hybrid_search
from src.context import expand_context, build_context, build_prompt
from src.generator import generate_answer

# Chargement des ressources
model = load_embedding_model()
index, chunks = load_index()
bm25 = create_bm25(chunks)

# Les cinq questions de test
tests = {
    "T1 - Explicite":
        "Quelles sont les conditions de passage en deuxième année de licence ?",

    "T2 - Explicite":
        "Quels sont les pourcentages des devoirs surveillés et des autres épreuves dans le régime exclusivement basé sur le contrôle continu ?",

    "T3 - Multi-passages":
        "Quelles sont les formes de formation en licence et quelles sont les conditions de passage en deuxième année ?",

    "T4 - Reformulation":
        "Est-ce que je peux passer en deuxième année de licence avec seulement 45 crédits ?",

    "T5 - Absente":
        "Quel est le mot de passe du réseau Wi-Fi de la bibliothèque universitaire de Sousse ?"
}

# Execution des tests
for test_name, question in tests.items():

    print("\n" + "=" * 60)
    print(test_name)
    print("=" * 60)

    print("\nQuestion :", question)

    # Retrieval hybride
    results = hybrid_search(
        question,
        model,
        index,
        chunks,
        bm25,
        top_k=5
    )

    print("\n===== TOP 5 CHUNKS =====")

    for rank, chunk in enumerate(results, 1):

        print("\nRang :", rank)
        print("Chunk ID :", chunk["chunk_id"])
        print("Source :", chunk["source"])
        print("Page :", chunk["page"])
        print("Score :", chunk["hybrid_score"])
        print("Texte :", chunk["text"])

    # Context augmentation
    expanded_chunks = expand_context(
        results, chunks, window=1
    )

    context = build_context(expanded_chunks)

    prompt = build_prompt(question, context)

    print("\n===== CONTEXTE ENRICHI =====")

    for chunk in expanded_chunks:
        print(
            "Chunk :", chunk["chunk_id"],
            "| Source :", chunk["source"],
            "| Page :", chunk["page"]
        )

    # Generation de la reponse
    print("\n===== REPONSE GENEREE =====")

    try:
        answer = generate_answer(prompt)
        print(answer)

    except Exception as error:
        print("Erreur de generation :", error)

print("\n===== FIN DES TESTS =====")