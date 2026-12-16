# R11b — rapport de consolidation du 16 décembre 2026

La mission autorise R11b et les corrections R09. L'état initial contenait déjà le
service hybride, le runner, les tests et les propositions d'encodage non commités.
Cette intervention les a conservés, vérifiés et complétés. Aucun nouvel audit
complet de phase 0, commit, push, téléchargement, appel Groq ou index serveur.

| Jalon | État actuel |
|---|---|
| R10 | Implémenté et accepté hors ligne ; migration serveur UNVERIFIED |
| R09 | 50 questions, 63 qrels, 50 réponses ; propositions d'encodage présentes ; tout PENDING_HUMAN_REVIEW |
| R11a | BM25 implémenté hors ligne ; inférence BM25 réelle et serveur UNVERIFIED |
| R11b | Fusion RRF et intégration RAG validées hors ligne ; serveur/inférences réelles UNVERIFIED |
| R11c | Non commencé ; prochaine étape à valider séparément |

## Architecture réalisée

Question et filtres allowlistés → index Dense et Sparse existants → candidats
par branche → contrôle des snapshots et du corpus logique → RRF par UUID →
top-k canonique → generate_answer / assemble_answer existants → StructuredAnswer.

Le fingerprint logique couvre tous les passages actifs, leurs textes et leurs
métadonnées, dont versions et empreintes source. Les snapshots techniques gardent
leurs propres identifiants et contrats d'inférence ; ils ne doivent pas être égaux.
Le service vérifie les filtres, les passages et la stabilité du registre. Les
incohérences donnent un HybridRetrievalError avec code et branche ; les erreurs
runtime/infrastructure restent des erreurs, jamais une absence normale de preuves.

Les réponses conservent question, méthode, texte canonique, UUID, source, version,
section/page, citation, rang final, rangs et scores bruts des branches, score RRF,
filtres et provenance des snapshots. Le champ historique snapshot reste une ancre
de compatibilité pour l'assemblage RAG ; les preuves d'index hybride sont les
champs corpus_snapshot, dense_snapshot, sparse_snapshot et contrats associés.

RRF utilise des rangs à partir de 1, c=60 par défaut, 10 candidats par branche
par défaut et le k final demandé. Les égalités suivent meilleur rang de branche,
puis UUID ascendant. Une branche absente ne contribue pas ; les doublons par UUID
ne cumulent pas plusieurs contributions d'une même branche.

| Passage | Dense | Sparse | RRF avec c=60 |
|---|---:|---:|---|
| A | 1 | 2 | 1/61 + 1/62 |
| B | 2 | absent | 1/62 |
| C | absent | 1 | 1/61 |

Ordre : A, C, B. Aucun mélange direct des scores cosinus et BM25 ; RRF n'est pas
une probabilité. Les anciennes collections ne sont ni supprimées ni modifiées
par le service de recherche.

## Encodage R09

Les trois JSON se décodent strictement en UTF-8 et ne contiennent pas de BOM.
Le tableau avant/après figure dans
[evaluation/review/R09_ENCODING_PROPOSALS.md](../evaluation/review/R09_ENCODING_PROPOSALS.md).
Il décrit 42 champs concernant les 23 identifiants français signalés, plus un champ
anglais q-010 ; deux autres réponses anglaises q-033 et q-041 sont décrites après
le tableau. Les formulations corrigées étaient déjà présentes à l'entrée.

L'historique Git local ne contient pas de version des fichiers evaluation.
Les versions disponibles dans le dépôt sont les JSON actuels, le relevé des
extraits corrompus et les politiques anglaises sources. Les extraits ne suffisent
pas à reconstituer bit pour bit tous les textes originaux perdus.
Les réponses proposées sont à vérifier contre les passages cités ; les questions
sont des propositions linguistiques dont l'intention doit être confirmée humainement.

Une sonde non destructive a montré OutputEncoding=us-ascii dans PowerShell :
une chaîne construite avec U+00E9, U+2019, U+00E0 et envoyée à Python est reçue
comme trois points d'interrogation. Ce mécanisme de transport est reproduit ;
l'attribution au script historique exact reste non prouvée. Une lecture CP1252
peut également produire un affichage mojibake sans altérer les octets du fichier.

Pour les scripts, conserver read_text/write_text et open avec encoding="utf-8".
Pour les flux PowerShell vers un processus natif, définir explicitement :
~~~powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -Encoding UTF8 evaluation/data/questions.json
~~~
Ne pas tenter un remplacement automatique de tous les points d'interrogation.

Le validateur et les tests de non-régression refusent U+FFFD et un point
d'interrogation entre caractères de mot. Cette détection ciblée n'est pas un
correcteur linguistique universel. La fiche R09 a été régénérée via le générateur
qui refuse d'écraser une fiche annotée. Identifiants, splits, qrels et statuts
restent ceux du jeu candidat ; aucune validation humaine n'est déclarée.

## Travail complété et preuves

- Renforcement ciblé du service : contrats des modèles Dense/Sparse cohérents
  avec les snapshots attendus, rang de chaque hit Sparse cohérent avec la liste,
  snapshot de chaque hit Sparse cohérent avec la réponse de branche.
- Dix tests supplémentaires : question/filtres/contrat d'inférence altérés dans
  chaque branche, rang et snapshot de passage Sparse altérés, modes simples qui
  n'appellent pas la branche inutilisée.
- Vérification des implémentations présentes, régénération protégée de la fiche
  R09, consolidation des décisions, des limites et du plan de staging.
- Préparation de benchmark existante conservée : Dense/BM25/Hybrid, K=1/3/5/10,
  Hit/Precision/Recall/F1/MRR/MAP/nDCG ; uniquement development intégralement
  validé par question, réponse et qrels. Aucun score du dataset réel calculé.

| Vérification exécutée | Résultat |
|---|---|
| Suite à l'entrée | 291 passed in 20.00s |
| Ciblés hybride + runner après correction | 34 passed in 3.80s |
| Suite finale | **301 passed in 18.82s** |
| Ruff | All checks passed |
| pip check | No broken requirements found |
| git diff --check | Réussi |
| Validateur R09 | 50 questions / 63 qrels / 32 passages ; 50/63/50 annotations en attente |
| docker compose config --quiet | Réussi |
| docker info / docker compose ps | Échec : pipe dockerDesktopLinuxEngine absent |
| Qdrant /healthz, délai maximal 5 secondes | Connexion refusée à 127.0.0.1:6333 |

Un contrôle éphémère supplémentaire a lu les **32 passages réels du registre**
et synchronisé uniquement des collections Qdrant en mémoire avec les encodeurs
factices du module de tests. Il a vérifié UUID/textes/métadonnées exacts dans
chaque collection, 32 résultats hybrides canoniques avec candidats=32 et k=32,
citations, fingerprints distincts et huit filtres de catégorie retournant quatre
passages chacun. Le SHA-256 du registre avant/après est identique.
La première tentative utilisait à tort QdrantClient comme context manager ;
elle a échoué avant synchronisation. La reprise avec close() explicite a réussi.

Ces contrôles prouvent la mécanique hors ligne, pas la qualité du Dense, de BM25,
du français ni des réponses Groq. Aucun benchmark définitif ni amélioration de
pertinence ne peut être annoncé sans annotations revues et inférences réelles.

## Fichiers et périmètre Git

Le [plan de commits](GIT_CHECKPOINT.md#consolidation-r11b--plan-proposé-le-16-décembre-2026)
donne les fichiers complets et les hunks partagés pour cinq futurs commits :
audit de reprise, R10, R09, R11a, R11b. Il ne constitue pas un staging effectué.

Production/livrables R11b :
- src/ecommerce_assistant/retrieval/hybrid.py et snapshot.py (helper partagé).
- Extensions de retrieval/dense.py et retrieval/sparse.py pour filtres/provenance.
- rag/models.py, rag/answers.py et rag/pipeline.py : un seul pipeline canonique.
- evaluation/runner.py, scripts/search_hybrid_policies.py et evaluate_retrieval.py.
- tests/test_hybrid_retrieval.py et tests/test_evaluation_runner.py.
- docs/HYBRID_RETRIEVAL.md, présent rapport et suivi existant.

Livrables consolidés des jalons antérieurs :
- R10 : embeddings/dense.py, tests dense et fixtures de trois tests RAG/Groq.
- R09 : evaluation/data/*.json, evaluation/README.md, evaluation/review/*.md ;
  evaluation/{__init__,dataset,metrics,review}.py, render_r09_review.py et test dataset.
- R11a : embeddings/sparse.py, retrieval/{filters,sparse}.py, scripts
  index_sparse_policies.py et search_sparse_policies.py, tests sparse, extra sparse,
  docs/SPARSE_RETRIEVAL.md.
- Documentation partagée : README.md, docs/DECISIONS.md, DENSE_RETRIEVAL.md,
  GIT_CHECKPOINT.md, PHASE3_CLOSURE.md, PHASE4_PLAN.md, PROGRESS.md,
  PROJECT_AUDIT.md, PROJECT_PLAN.md et ROADMAP.md.

Aucune modification indépendante repérée n'a été supprimée. L'attribution
historique de chaque hunk local n'est pas reconstructible avec certitude ; la
répartition proposée est fonctionnelle, sans fabrication de dates ou d'historique.
Les états intermédiaires devront être vérifiés lors d'un staging autorisé.

## Commandes de démonstration et validation ultérieure

Contrôles hors ligne reproductibles :
~~~powershell
& .\.venv\Scripts\python.exe -m pytest -q tests/test_hybrid_retrieval.py tests/test_evaluation_runner.py
& .\.venv\Scripts\python.exe -m ecommerce_assistant.evaluation.dataset
~~~

Vérifier d'abord les services après démarrage manuel de Docker Desktop :
~~~powershell
docker info
docker compose config --quiet
docker compose ps
curl.exe --max-time 5 --fail http://127.0.0.1:6333/healthz
~~~
Si nécessaire, le démarrage du service prévu au compose est docker compose up -d.
Aucune de ces opérations de démarrage n'a été exécutée pendant cette mission.

Après autorisations distinctes d'indexation réelle et disponibilité des caches :
~~~powershell
& .\.venv\Scripts\python.exe scripts/index_policies.py
& .\.venv\Scripts\python.exe scripts/index_sparse_policies.py --confirm-real-indexing
~~~
Ajouter --download-model uniquement après autorisation distincte du téléchargement.
Ces commandes publient de nouveaux snapshots et conservent les anciennes collections.

Recherche sur les snapshots publiés (sans téléchargement ni indexation) :
~~~powershell
& .\.venv\Scripts\python.exe scripts/search_hybrid_policies.py "return deadline" --method dense --k 3
& .\.venv\Scripts\python.exe scripts/search_hybrid_policies.py "return deadline" --method sparse --k 3
& .\.venv\Scripts\python.exe scripts/search_hybrid_policies.py "return deadline" --method hybrid --k 3 --dense-candidates 10 --sparse-candidates 10 --rrf-constant 60
~~~

Uniquement après revue humaine des annotations development :
~~~powershell
& .\.venv\Scripts\python.exe scripts/evaluate_retrieval.py
~~~
Le runner refuse explicitement le dataset courant sans question development
entièrement validée. Le split test est exclu des calculs et du réglage ;
la validation structurelle lit néanmoins les fichiers complets.

Fin du périmètre autorisé : R11b. Prochaine proposition : R11c — CrossEncoder
Reranking, après validation utilisateur ; aucun Text-to-SQL, MCP ou LangGraph ajouté.
