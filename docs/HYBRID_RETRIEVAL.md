# R11b — Hybrid Retrieval par Reciprocal Rank Fusion

## Statut et architecture

R11b est implémenté et testé hors ligne. `PolicyRetrievalService` réutilise les
index Dense et BM25 existants et expose les modes `dense`, `sparse` et `hybrid`.
En mode hybride, les deux branches reçoivent la même question et les mêmes filtres
allowlistés; seul leur nombre de candidats diffère. L'hybride ne réencode ni les
passages ni les données de registre et n'écrit aucune collection.

Le service compare un fingerprint logique du corpus actif qui couvre les UUID,
textes, versions, hashes source et métadonnées. Il vérifie également chaque
snapshot technique de branche et chaque résultat contre le registre avant fusion.
Les empreintes Dense et Sparse restent distinctes et sont rapportées séparément.
Les anciens alias et collections ne sont pas modifiés.

Le champ `snapshot` du contrat de recherche conserve l'ancre de compatibilité de
l'assemblage RAG historique; il ne représente pas à lui seul un snapshot hybride.
Pour l'audit, lire `corpus_snapshot`, `dense_snapshot` et `sparse_snapshot`.
`dense_embedding` et `sparse_embedding` identifient les contrats réellement utilisés.
Les résultats conservent aussi les rangs et scores bruts des branches, le rang final,
le score RRF, les filtres demandés, les textes/métadonnées canoniques et les citations.

Les erreurs de cohérence ont un code (`corpus_mismatch`, `snapshot_mismatch`,
`filter_mismatch`, `passage_mismatch`, `branch_result_invalid` ou `branch_failure`).
Les erreurs d'infrastructure et d'inférence sont propagées; une branche défaillante
n'est jamais remplacée par une liste vide ou par les résultats de l'autre branche.

## Reciprocal Rank Fusion

Pour un passage `d`, avec rangs commençant à 1 :

```text
RRF(d) = somme de 1 / (c + rang)
```

La constante `c` vaut initialement 60. Une branche où le passage est absent ne
contribue pas. Exemple avec `c=60` :

| Passage | Rang Dense | Rang BM25 | Calcul RRF |
|---|---:|---:|---|
| A | 1 | 2 | `1/61 + 1/62` |
| B | 2 | absent | `1/62` |
| C | absent | 1 | `1/61` |

A est premier, C précède B. Les égalités sont départagées par le meilleur rang
de branche, puis par UUID ascendant. Les doublons sont fusionnés par UUID. Un score
RRF est un score de classement, **pas une probabilité**; les scores cosinus Dense
et BM25 ne sont jamais additionnés.

La profondeur des candidats Dense et BM25 est réglable, avec une valeur initiale
de 10 pour chaque branche; le `k` de la requête détermine le nombre final de passages.

## Recherche et intégration RAG

Le script lit uniquement les snapshots déjà publiés. Il ne télécharge pas de modèles
et ne lance pas d'indexation :

```powershell
& .\.venv\Scripts\python.exe scripts\search_hybrid_policies.py `
  "How long do I have to request a return?" --method hybrid --k 5 `
  --dense-candidates 10 --sparse-candidates 10 --rrf-constant 60

& .\.venv\Scripts\python.exe scripts\search_hybrid_policies.py `
  "return deadline" --method dense --category returns --k 3

& .\.venv\Scripts\python.exe scripts\search_hybrid_policies.py `
  "refund label cost" --method sparse --category refunds --k 3
```

`answer_question` accepte le service de retrieval et route les résultats vers le
même `generate_answer` et le même `assemble_answer`. Les citations restent des
sélections d'UUID complets; l'assemblage vérifie la provenance et le fingerprint
logique contre le registre avant et après génération. L'answer structurée conserve
la méthode, les snapshots, les rangs et scores utilisés. Aucune seconde chaîne RAG
n'est introduite.

## Préparation du benchmark R09

Le runner compare Dense, BM25 et Hybrid sur les mêmes questions de **development**
dont la question, chaque qrel et la réponse de référence sont tous marqués
`HUMAN_VALIDATED`. Les questions encore en attente sont exclues; les questions
sans réponse sont comptées séparément et ne contribuent pas aux métriques de
classement. Le split test n'est jamais lu pour le réglage. Cutoffs : K=1, 3, 5, 10.
Le temps mesuré est celui de l'appel de recherche et inclut le premier chargement
du modèle quand il a lieu.

```powershell
& .\.venv\Scripts\python.exe scripts\evaluate_retrieval.py
```

Le runner s'arrête explicitement si aucun cas development n'est entièrement validé.
Les annotations R09 actuelles restent `PENDING_HUMAN_REVIEW`; aucun score ni
benchmark n'a donc été calculé. La préparation ne constitue pas un résultat
scientifique.

## Vérification

```powershell
& .\.venv\Scripts\python.exe -m pytest -q tests\test_hybrid_retrieval.py tests\test_evaluation_runner.py
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
```

Les tests d'index utilisent Qdrant en mémoire et des encodeurs déterministes
factices. Ils vérifient RRF, les snapshots incompatibles, les versions, les filtres,
les erreurs de branche et le passage dans l'assemblage canonique. Ils ne mesurent
pas la qualité des vrais modèles. L'intégration au serveur Qdrant et les inférences
réelles Dense/BM25 restent **UNVERIFIED** tant que Docker/Qdrant n'est pas accessible.

## Consolidation du 16 décembre 2026

Les contrats de modèles et les traces rang/snapshot de chaque hit Sparse sont
vérifiés avant fusion. 34 tests hybride/runner et 301 tests complets passent.
Le contrôle supplémentaire des 32 passages réels, avec Qdrant mémoire et encodeurs
factices, conserve textes, métadonnées et citations ; huit filtres retournent
quatre passages chacun et le registre reste inchangé. Voir le
[rapport complet](R11B_REPORT.md), les propositions R09 et le plan Git sélectif.
