# RAG classique et Agentic RAG

Modèle des deux systèmes : `qwen/qwen3.8-27b`. Le temps ne compte pas les attentes imposées par le quota Groq.

## A. Sources identiques : documents uniquement

| Mesure | RAG classique | Agentic RAG |
|---|---:|---:|
| Exactitude (/2) | 1,80 | 2 |
| Pertinence (/2) | 1,80 | 1,80 |
| Réponses avec hallucination | 0 | 0 |
| Temps moyen (s) | 2,64 | 4,05 |
| Tokens moyens | 1702 | 4594 |
| Appels LLM moyens | 1 | 2,80 |
| Tokens d'entrée (total) | 7994 | 22039 |
| Tokens de sortie (total) | 518 | 931 |

| Question | Système | Exactitude | Pertinence | Hallucination | Outils | Commentaire |
|---|---|:---:|:---:|:---:|---|---|
| D1 : Quelles sont les conditions de passage en deuxième année de licence ? | RAG classique | 2 | 2 | non | - | Les trois voies, présentées comme alternatives |
| D1 : Quelles sont les conditions de passage en deuxième année de licence ? | Agentic RAG | 2 | 2 | non | recherche_documents | Les trois voies, article et page corrects |
| D2 : Quels sont les pourcentages des devoirs surveillés et des autres épreuves dans le régime exclusivement basé sur le contrôle continu ? | RAG classique | 2 | 2 | non | - | 80 % et 20 % |
| D2 : Quels sont les pourcentages des devoirs surveillés et des autres épreuves dans le régime exclusivement basé sur le contrôle continu ? | Agentic RAG | 2 | 2 | non | recherche_documents | 80 % et 20 % |
| D3 : Quelles sont les formes de formation en licence et quelles sont les conditions de passage en deuxième année ? | RAG classique | 1 | 1 | non | - | Formes correctes ; conditions de passage non trouvées |
| D3 : Quelles sont les formes de formation en licence et quelles sont les conditions de passage en deuxième année ? | Agentic RAG | 2 | 2 | non | recherche_documents | Deux recherches séparées : réponse complète |
| D4 : Est-ce que je peux passer en deuxième année de licence avec seulement 45 crédits ? | RAG classique | 2 | 2 | non | - | Correct |
| D4 : Est-ce que je peux passer en deuxième année de licence avec seulement 45 crédits ? | Agentic RAG | 2 | 2 | non | recherche_documents | Correct |
| D5 : Quel est le mot de passe du réseau Wi-Fi de la bibliothèque universitaire de Sousse ? | RAG classique | 2 | 2 | non | - | Dit que l'information est absente |
| D5 : Quel est le mot de passe du réseau Wi-Fi de la bibliothèque universitaire de Sousse ? | Agentic RAG | 2 | 1 | non | - | Refuse comme hors sujet, sans chercher |

![A. Sources identiques : documents uniquement](comparaison_documents.png)

## B. Valeur ajoutée de SQL et du Web

| Mesure | RAG classique | Agentic RAG |
|---|---:|---:|
| Exactitude (/2) | 0 | 2 |
| Pertinence (/2) | 0 | 1,60 |
| Réponses avec hallucination | 0 | 0 |
| Temps moyen (s) | 2,20 | 5,93 |
| Tokens moyens | 1511 | 4353 |
| Appels LLM moyens | 1 | 3 |
| Tokens d'entrée (total) | 7455 | 20070 |
| Tokens de sortie (total) | 100 | 1697 |

| Question | Système | Exactitude | Pertinence | Hallucination | Outils | Commentaire |
|---|---|:---:|:---:|:---:|---|---|
| M1 : Combien d'étudiants sont inscrits en IoT ? | RAG classique | 0 | 0 | non | - | Refus honnête : l'information n'est pas dans les documents |
| M1 : Combien d'étudiants sont inscrits en IoT ? | Agentic RAG | 2 | 2 | non | recherche_sql | 6 étudiants |
| M2 : Quel étudiant a la meilleure moyenne et quelle est cette moyenne ? | RAG classique | 0 | 0 | non | - | Refus honnête : l'information n'est pas dans les documents |
| M2 : Quel étudiant a la meilleure moyenne et quelle est cette moyenne ? | Agentic RAG | 2 | 2 | non | recherche_sql | Mariem Gharbi, 17,30 |
| M3 : Quelles sont les actualités récentes des universités tunisiennes ? | RAG classique | 0 | 0 | non | - | Refus honnête : l'information n'est pas dans les documents |
| M3 : Quelles sont les actualités récentes des universités tunisiennes ? | Agentic RAG | 2 | 1 | non | recherche_web | Fidèle aux extraits ; une page est une offre d'emploi |
| M4 : Youssef Trabelsi peut-il passer en deuxième année selon ses résultats ? | RAG classique | 0 | 0 | non | - | Refus honnête : l'information n'est pas dans les documents |
| M4 : Youssef Trabelsi peut-il passer en deuxième année selon ses résultats ? | Agentic RAG | 2 | 2 | non | recherche_documents, recherche_sql | 9,00 et 48 crédits : admis par les crédits |
| M5 : Donne le nombre d'étudiants en IoT, les conditions de passage en deuxième année et une actualité universitaire tunisienne récente. | RAG classique | 0 | 0 | non | - | Refuse tout, même les conditions de passage |
| M5 : Donne le nombre d'étudiants en IoT, les conditions de passage en deuxième année et une actualité universitaire tunisienne récente. | Agentic RAG | 2 | 1 | non | recherche_documents, recherche_sql, recherche_web | Trois parties traitées ; actualités peu précises |

![B. Valeur ajoutée de SQL et du Web](comparaison_sources.png)
