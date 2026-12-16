# Phase 4 — Conception du retrieval avancé

## Ordre validé pour la conception

L'utilisateur a choisi le 19 novembre 2026 de conserver phase 4 = retrieval,
phase 5 = SQL/MCP/agent. R10 et R11a ont été implémentés hors ligne; R11b est
maintenant implémenté et testé hors ligne. R10/R11a/R11b restent UNVERIFIED sur
serveur réel, Docker/Qdrant étant inaccessible. R09 demeure soumis à validation
humaine. R11c est maintenant implémenté hors ligne ; voir RERANKING_REWRITING.md.
R11d est finalisé : phase 4 clôturée techniquement hors ligne. La validation
scientifique reste UNVERIFIED ; voir RETRIEVAL_BENCHMARK.md. R06 n'est pas commencé.

La phase 4 de `PROJECT_PLAN.md` attend BM25, recherche hybride, CrossEncoder et
comparaison préliminaire. R11 porte ces fonctionnalités ; nous le décomposons en
R11a/4A, R11b/4B, R11c/4C et R11d/4D. R09 (annotations) et R10 (contrat d'inférence)
conservent leurs identifiants et servent de préparation, sans renommer R06–R08.

## Architecture cible et compatibilité

```mermaid
flowchart TD
    SRC[Catalogue actif] --> REG[(Registre existant)]
    REG --> SPEC[Contrat de snapshot complet]
    SPEC --> D[Dense Sentence Transformers]
    SPEC --> S[Sparse BM25 FastEmbed]
    D --> QD[(Snapshots denses)]
    S --> QS[(Snapshots sparse, alias séparé)]
    QD --> MODE[Dense / BM25 / hybride RRF]
    QS --> MODE
    MODE --> RE[CrossEncoder facultatif]
    RE --> HITS[Hits avec IDs, scores et trace de méthode]
    HITS --> ANSWER[Contrat de preuves et assemblage canonique]
```

Conserver les chunks, UUID, versions, filtres documentaires et registre complet.
Conserver le dense comme baseline reproductible et les collections historiques.
R11a utilise FastEmbed 0.9.1 (`Qdrant/bm25`), qdrant-client 1.15.1 et le serveur
configuré 1.15.5. L'API du client et le modificateur IDF ont été vérifiés avec
Qdrant en mémoire ; le serveur Docker reste inaccessible. Les téléchargements
restent explicites et sont interdits à l'import/tests offline.

Les contrats dense et sparse sont isolés : alias/collections et fingerprints
distincts, mêmes UUID et métadonnées canoniques. R11a ne modifie ni ne migre la
collection dense. Le futur hybride devra définir un contrat partagé et vérifier
explicitement l'alignement des snapshots avant fusion. Le reranker reste une
configuration d'exécution à tracer, sans prétendre qu'il modifie les vecteurs.

Cette extension devra préserver un seul validateur canonique, les snapshots
complets, les anciennes réponses/citations et les refus de mismatch. Ne pas
présenter un fingerprint dense comme preuve d'un index hybride. Utiliser un alias
distinct pour les nouveaux schémas, plutôt que modifier la collection dense active.

## Préparations R09 et R10

R10 a été implémenté après autorisation : `EmbeddingSpec` enregistre aussi
Transformers/Tokenizers et l'owner dense passe à v2. Les tests in-memory vérifient
l'invalidation de fingerprint, la migration d'alias et la conservation des anciens
snapshots. La migration sur le serveur Qdrant réel reste UNVERIFIED, car Docker est
indisponible. Depuis R11b, les snapshots Dense et Sparse sont distincts et un fingerprint du
corpus logique permet de vérifier leur compatibilité ; voir HYBRID_RETRIEVAL.md.

R09 contient 50 questions candidates, 63 qrels et 50 réponses proposées, toutes
`PENDING_HUMAN_REVIEW`. Une fiche de revue lisible fournit les 50 questions, les
passages exacts et les champs des deux réviseurs. Les corrections d'encodage
R09 restent des propositions en attente de validation humaine. Le jeu couvre les 32 passages actifs et sépare 30 questions de
développement de 20 de test. Voir [evaluation/README.md](../evaluation/README.md)
et la [fiche de revue](../evaluation/review/R09_HUMAN_REVIEW.md), ainsi que les fichiers de [questions](../evaluation/data/questions.json),
[qrels](../evaluation/data/qrels.json) et
[réponses proposées](../evaluation/data/reference_answers.json).

**Validation encore attendue :** revue humaine R09, disponibilité du serveur Qdrant
et tests d'intégration réels R10/R11a. Aucun baseline ni score R09 n'est publié.

| Jalon | Objectif et fichiers futurs/concernés | Dépendances | Acceptation, tests et résultat démontrable | Risques |
|---|---|---|---|---|
| R09 — DATASET CANDIDAT | `evaluation/data/{questions,qrels,reference_answers}.json`, guide et contrats/tests | Autorisation R09 ; manifeste DemoShop et registre actif | 50 questions ; 63 qrels ; 8 documents/32 passages vérifiés ; FR/EN, development/test ; 14 tests R09 et 231 tests complets réussis ; validation automatique réussie. Tout reste `PENDING_HUMAN_REVIEW`; aucune baseline | Éviter les fuites sémantiques ; réviser manuellement les questions, réponses et niveaux |
| R10 — IMPLEMENTED hors ligne | Enregistrer les versions Transformers/Tokenizers dans `embeddings/dense.py`, incrémenter l'owner dense, adapter les tests ; contrat sparse à part | Autorisation utilisateur ; versions installées et lock lues sans modèle/API | 217 tests complets ; un changement de chaque version runtime invalide le snapshot ; migration d'un alias dense v1 et conservation de l'ancienne collection vérifiées avec Qdrant mémoire. Serveur réel UNVERIFIED | Réindexation requise sur Qdrant réel |
| R11a — BM25 sparse, implémenté hors ligne | `embeddings/sparse.py`, `retrieval/sparse.py`, scripts et tests dédiés | Autorisation R11a ; dépendances vérifiées ; R09 en revue humaine | Alias/collections séparés, même registre/UUID/métadonnées, IDF, hash des fichiers modèle, citations canoniques ; Qdrant mémoire validé. Serveur réel UNVERIFIED ; aucun benchmark | Ne pas indexer réellement avant disponibilité Qdrant et validation humaine R09 |

Le jeu de phase 6 reste à terme d'au moins 50 questions revues selon le plan
existant. La comparaison préliminaire peut utiliser un sous-ensemble de développement
explicitement limité ; ne pas annoncer que l'objectif scientifique final est rempli.

## R11a / 4A — BM25 versionné

**Implémenté hors ligne ; intégration réelle serveur UNVERIFIED.** FastEmbed
0.9.1, son modèle `Qdrant/bm25` et la méthode `query_embed` ont été confirmés ;
le client 1.15.1 expose `SparseVectorParams(modifier=IDF)` et `query_points` sparse.
Qdrant en mémoire a accepté une collection sparse IDF, l'indexation, le scroll
avec vecteurs, les filtres et la recherche. Docker/Qdrant local reste indisponible.

- Les modèles chargent uniquement lors de l'encodage, utilisent le cache local et
  refusent les téléchargements sans `--download-model`. Le snapshot enregistre les
  versions FastEmbed, mmh3, stemmer, paramètres BM25 et le hash des fichiers modèle.
- Un alias et des collections sparse distincts conservent le dense. La publication
  est atomique ; les snapshots antérieurs sont conservés. Les UUID actifs, payloads,
  vectors et citations canoniques sont vérifiés.
- La revue R09 est disponible dans `evaluation/review/R09_HUMAN_REVIEW.md`, mais
  ses annotations restent en attente. Aucun score ni baseline Dense/BM25 n'est produit.
- Les tests unitaires/mocks et Qdrant en mémoire sont séparés de l'intégration au
  serveur. Les commandes et limites figurent dans [SPARSE_RETRIEVAL.md](SPARSE_RETRIEVAL.md).

L'indexation serveur réelle exige la disponibilité du service, une revue R09
humaine préalable et l'option explicite `--confirm-real-indexing`. Aucune collection
réelle n'a été créée, modifiée ou supprimée pendant ce jalon.

## R11b / 4B — Recherche hybride

**Implémenté hors ligne ; intégration au serveur réel UNVERIFIED.** Le service
`retrieval/hybrid.py` route Dense, BM25 et Hybrid en réutilisant les deux index.
Le mode hybride transmet les mêmes filtres, vérifie les empreintes corpus logiques,
les snapshots de branche et toutes les métadonnées contre le registre avant fusion.
Le RRF configurable part de `c=60`; les profondeurs de candidats commencent à 10
par branche. Les traces conservent les rangs et scores d'origine et le score RRF,
qui n'est ni une probabilité ni une somme de scores cosinus/BM25.

Le contrat étendu reste compatible avec `PolicySearchResponse` dense et
`assemble_answer`; le service s'intègre à `answer_question` et au pipeline
LangChain/Groq déjà présent, sans second pipeline RAG. Les snapshots Dense et Sparse
restent distincts, et un fingerprint logique indépendant permet de vérifier leur
compatibilité. Aucun index n'est écrit ou migré par la recherche hybride.

Fichiers : `retrieval/snapshot.py`, `retrieval/hybrid.py`,
`scripts/search_hybrid_policies.py`, `tests/test_hybrid_retrieval.py`,
`docs/HYBRID_RETRIEVAL.md`, ainsi que les contrats de réponse et l'assemblage RAG.
Tests mémoire couvrent RRF manuel, égalités, doublons, filtres, corpus et versions
incompatibles, erreurs de branche et citations canoniques.

## R11c / 4C — Reranking et Query Rewriting

**Implémentés hors ligne après autorisation explicite.** CrossEncoder configurable
épinglé, CPU lazy/cache/local-only, batch, N=20/K=5, tokens contrôlés et logits non
calibrés ; conservation de tous les champs canoniques, rangs et scores d'origine.
Réécriture LangChain/Groq optionnelle et extractive, question complète préservée,
un appel maximum avec autorisation d'API distincte et fallback explicite.
La question originale sert toujours au reranker et au pipeline RAG existant.

27 tests ciblés et 326 tests complets passent ; contrôle des 32 passages réels
avec Qdrant mémoire et modèles factices réussi. Réel UNVERIFIED : Docker absent,
modèle reranker épinglé non présent dans le cache configuré, aucun appel Groq.
Voir [rapport, fichiers, paramètres, limites FR/EN](RERANKING_REWRITING.md).

## R11d / 4D — Préparation de la comparaison préliminaire

- Objectif : comparer dense, BM25, hybride et hybride+reranker sur le même jeu
  annoté de développement ; préparer les scripts réutilisables de phase 6.
- Le runner `evaluation/runner.py` et `scripts/evaluate_retrieval.py` sont préparés
  pour Dense, BM25, Hybrid, Hybrid+CrossEncoder et Hybrid+CrossEncoder+Rewriting,
  K=1/3/5/10, métriques R09, latence totale, temps de stages et fallbacks.
- Aucun résultat n'est exécuté ou publié tant que les annotations dev ne sont pas
  entièrement validées et que Qdrant réel n'est pas accessible.
- Dépendances : R09, R11a–c, décisions de k/candidats et séparation dev/test.
- Acceptation : version du corpus/snapshot/questions, seed, date, environnement,
  modèles et configs enregistrés, succès et erreurs conservés. Recall/Precision/Hit,
  MRR et nDCG sur exemples de métriques connus ; latences mesurées, chargement séparé.
- Tests : formules sur classements connus, cas sans pertinent, doublons, dénominateurs,
  références absentes ; aucun LLM juge ou coût API implicite.
- Risques : surapprentissage sur un corpus de 32 passages, corpus FR/EN asymétrique,
  sélection de seuls exemples réussis, confusion smoke/benchmark final.
- Démonstration : comparaison exportable avec tailles d'échantillons et limites explicites.

## Sortie de phase et lien avec l'agent

Après R11d, la phase 4 est **TECHNICALLY_CLOSED_OFFLINE** : fonctionnalités,
runner, exports et tests hors ligne livrés. Une comparaison réelle reste requise
pour la validation expérimentale ; les annotations en attente ne sont pas une
preuve scientifique. Voir la [matrice de clôture](RETRIEVAL_BENCHMARK.md).

Cette clôture permet de proposer les travaux indépendants de phase 5. R06
(service SQL sécurisé et Text-to-SQL) nécessite une autorisation séparée ; aucun
SQL dynamique, MCP, LangGraph ou développement UI n'a commencé pendant R11d.
