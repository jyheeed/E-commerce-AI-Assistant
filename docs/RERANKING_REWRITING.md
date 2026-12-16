# R11c — CrossEncoder et Query Rewriting

**Implémenté et testé hors ligne ; inférence réelle, Groq rewriting et serveur
Qdrant UNVERIFIED.** R11b est accepté ; aucune phase SQL/MCP/agent/UI commencée.

## Pipeline et configuration

Question originale → réécriture optionnelle → Dense / Sparse / Hybrid →
20 candidats hybrides au maximum par défaut → CrossEncoder facultatif →
5 passages finaux par défaut → pipeline RAG existant.

AdvancedPolicyRetrievalService réutilise les index existants. Le mode
hybrid_reranked prend N candidats de chaque branche avant fusion RRF et conserve
au plus N candidats fusionnés pour le CrossEncoder (N=20). Il ne modifie pas la
configuration partagée de base. Le k final reste celui de PolicySearchRequest.
Rewriting est un paramètre indépendant utilisable avec les quatre modes.

Les UUID, textes, métadonnées, sources, versions, citations, fingerprints et
scores Dense/BM25/RRF restent inchangés. Chaque hit reclassé reçoit
pre_rerank_rank, cross_encoder_score et rank. Le champ score historique reste
le score RRF ; lire cross_encoder_score pour expliquer le classement final.
Égalités : rang avant reranking, puis UUID. Les scores CrossEncoder sont des
logits non calibrés, pas des probabilités.

Le reranker reçoit toujours la **question originale**, comme le générateur.
L'assemblage canonique assemble_answer reste l'unique validateur des preuves.
StructuredAnswer conserve les traces de réécriture, les temps mesurés, le contrat
du reranker et les rangs/scores avant/après. Aucun index n'est écrit.

## Modèle et dépendances

Baseline : cross-encoder/ms-marco-MiniLM-L6-v2, identifiant officiel sans tiret
entre L et 6. Révision vérifiée dans les métadonnées publiques et config.json :
233902d25c440f23af6f7d6e94d2946bac0bee0a. La configuration publique décrit
BertForSequenceClassification, six couches, une sortie et 512 positions.
L'ancienne valeur Settings proposait un modèle multilingue non implémenté ;
le défaut R11c suit maintenant la baseline autorisée, tout en restant configurable.

La [fiche officielle](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2)
déclare l'anglais et un entraînement MS MARCO. Accepter des chaînes françaises
ne prouve pas la pertinence FR ni le classement croisé question FR / passage EN.
L'alternative [mmarco-mMiniLMv2-L12-H384-v1](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1)
utilise mMARCO multilingue traduit automatiquement et une base MiniLMv2
multilingue. Elle est proposée pour une comparaison FR/EN ultérieure, sans
garantie de supériorité ni changement automatique du modèle.

Aucune dépendance ajoutée. L'extra retrieval fournit sentence-transformers et
Torch ; generation fournit LangChain/Groq. API installée inspectée :
sentence-transformers 5.7.0. Les signatures acceptent cache_folder, revision,
local_files_only, activation_fn, device CPU et predict par batch.
Le contrat enregistre les versions Sentence Transformers, Torch, Transformers,
Tokenizers, la révision, la limite de tokens et le type de score.
Ces contrôles d'API/configuration ne sont pas une inférence réelle validée.

Settings centralise :
- reranker_model et reranker_revision : modifier les deux pour un autre modèle.
- reranker_max_tokens=512, reranker_candidates=20, reranker_batch_size=8.
- model_cache et rewrite_timeout_seconds=15.
- retrieval_k=5 et groq_model existants.

Chargement lazy, cache local et local-only par défaut ; CPU imposé pour cette
baseline reproductible. L'autorisation de téléchargement est séparée et explicite.
La tête doit être scalaire ; Identity désactive toute transformation de probabilité.
Le tokenizer contrôle la paire complète, tokens spéciaux compris, avant predict.
Une paire trop longue est refusée par token_limit_exceeded ; aucune troncature
silencieuse. Modèle absent : model_unavailable ; inférence invalide/NaN/erreur :
inference_failed. Pas de fallback masquant une panne du reranker en résultat normal.
Le batching et N bornent le travail ; aucun timeout dur d'inférence CPU n'est garanti.

## Réécriture et limites explicites

QueryRewriter utilise ChatPromptTemplate → ChatGroq.with_structured_output,
avec le modèle Groq existant. Un seul appel au maximum par demande,
max_retries=0, timeout=15 secondes et 256 tokens de sortie au maximum.
La création du client et l'appel sont lazy. La télémétrie LangSmith est désactivée
comme dans la génération existante.

La stratégie est **extractive et additive**, plus conservative qu'une traduction
ou paraphrase libre : le LLM propose une phrase de focus copiée de la question.
Le code refuse un focus absent de la source, un schéma invalide, une sortie vide
ou une requête de plus de 4096 caractères. Il conserve toute la question originale
et ajoute ce focus sur une nouvelle ligne. Cela conserve nombres, dates,
conditions et exceptions et n'ajoute aucun fait lexical absent. Cela ne garantit
pas une meilleure pertinence ; l'effet de l'emphase doit être évalué.

Exemple : « Quel est le délai après 14 jours, sauf défaut ? » peut devenir la
question complète suivie de « délai ». L'exemple de traduction libre fourni dans
la mission n'est pas activé : une requête anglaise inventée à partir d'une question
française déclenche le fallback. Les questions FR et EN sont couvertes hors ligne.

Trace : original_query, rewritten_query (requête effective), status
disabled/rewritten/unchanged/fallback, modèle, latence et catégorie d'erreur.
Une sortie invalide, un refus d'API ou une panne conserve explicitement la question
originale. Aucun message brut de fournisseur n'est exposé. Les tentatives de
réécriture échouées restent visibles et comptées par le runner.

## Commandes de démonstration

Tests sans réseau, sans modèle téléchargé :
~~~powershell
& .\.venv\Scripts\python.exe -m pytest -q tests/test_reranking.py tests/test_query_rewriting.py tests/test_evaluation_runner.py
~~~

Après disponibilité du serveur et de ses snapshots existants :
~~~powershell
& .\.venv\Scripts\python.exe scripts/search_reranked_policies.py "What is the refund deadline?" --method hybrid_reranked --candidates 20 --k 5
& .\.venv\Scripts\python.exe scripts/search_reranked_policies.py "What is the refund deadline?" --method hybrid --rewrite
~~~
La seconde commande n'appelle pas Groq sans --allow-rewrite-api et expose un
fallback api_not_authorized. Après autorisation distincte d'appel réel, ajouter
--allow-rewrite-api. Après autorisation distincte de téléchargement, ajouter
--download-model pour le CrossEncoder. Aucun de ces appels réels n'a été effectué.

Les modèles de recherche Dense/Sparse conservent leurs propres caches et
permissions ; --download-model n'autorise que le reranker. Aucune indexation
n'est déclenchée par ces scripts.

## Préparation de R11d

Le runner conserve ses trois variantes par défaut et permet via
AdvancedPolicyRetrievalService les cinq variantes :
dense, sparse, hybrid, hybrid_reranked, hybrid_reranked_rewritten.
Il prépare Hit@K, Precision@K, Recall@K, F1@K, MRR, MAP, nDCG@K
aux cutoffs 1/3/5/10, latence totale et temps moyens supplémentaires de reranking/
réécriture. La latence inclut le premier chargement local du modèle.
rewrite_fallbacks distingue une tentative de réécriture d'une réécriture réussie ;
un fallback n'est jamais présenté comme un succès. Ce n'est pas encore une étude
scientifique ni une mesure d'abstention des questions sans réponse.

Après validation humaine de development seulement, disponibilité des modèles/
snapshots et autorisation des appels Groq :
~~~powershell
& .\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --include-r11c --allow-rewrite-api
~~~
Le garde R09 précède toute recherche/inférence. Les annotations actuelles restent
PENDING_HUMAN_REVIEW ; aucun benchmark ni score réel du dataset n'a été calculé.
Le split test est exclu du réglage et des métriques.

## Vérifications du 16 décembre 2026

| Contrôle | Résultat |
|---|---|
| Tests ciblés reranking / rewriting / runner | 27 passed in 4.82s |
| Suite complète | **326 passed in 22.53s** |
| Ruff | All checks passed |
| pip check | No broken requirements found |
| git diff --check | Réussi |
| CLI de démonstration --help | Réussi, sans inférence |
| Contrôle hors ligne des 32 passages réels | Réussi pour cinq configurations, 20 candidats / top-5, huit filtres de catégorie |
| Registre et alias après recherches | Inchangés ; SHA-256 du registre identique |
| Docker (un contrôle uniquement) | Pipe dockerDesktopLinuxEngine absent |
| Cache du reranker épinglé | config.json, model.safetensors et pytorch_model.bin absents du cache configuré |
| Modèles réels / Groq rewriting / Qdrant serveur | UNVERIFIED |

Les contrôles des 32 passages utilisent Qdrant mémoire, encodeurs, CrossEncoder et
LLM factices. Les vrais textes, métadonnées, UUID et citations sont préservés.
Aucun poids téléchargé ; seules les métadonnées et le petit config.json publics
du modèle ont été consultés pour vérifier le contrat technique.

## Fichiers et Git

Créés :
- src/ecommerce_assistant/retrieval/{traces,reranking,rewriting,advanced}.py
- scripts/search_reranked_policies.py
- tests/test_reranking.py et tests/test_query_rewriting.py
- docs/RERANKING_REWRITING.md (ce rapport).

Modifiés pour R11c :
- src/ecommerce_assistant/config.py et retrieval/dense.py (contrats uniquement).
- rag/{models,answers,pipeline}.py.
- evaluation/runner.py et scripts/evaluate_retrieval.py.
- README.md, docs/PHASE4_PLAN.md, PROGRESS.md, DECISIONS.md, GIT_CHECKPOINT.md,
  ROADMAP.md et PROJECT_PLAN.md.

Commit proposé : feat(retrieval): add cross-encoder reranking and query rewriting.
Les fichiers partagés avec R11b demandent une sélection par hunks ; voir
[GIT_CHECKPOINT.md](GIT_CHECKPOINT.md). Aucun staging, commit ou push effectué.

Arrêt après R11c. Prochaine étape proposée : R11d, revue humaine R09 et validation
réelle autorisée avant comparaison ; aucun R06/R07/R08 ni développement UI.
