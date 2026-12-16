# R11d — Benchmark retrieval et clôture technique de phase 4

**TECHNICALLY_CLOSED_OFFLINE — performances réelles UNVERIFIED.**
R11c est accepté, R11d terminé. Aucun benchmark scientifique réel n'a été exécuté.
La clôture technique autorise une proposition de travaux indépendants R06 ;
elle ne constitue pas une autorisation de commencer R06.

## Comparaison et conventions

Le runner existant compare Dense, BM25, Hybrid RRF, Hybrid+CrossEncoder et
Hybrid+CrossEncoder+Rewriting avec les mêmes questions et filtres de catégorie.
Le filtre de catégorie provient du dataset et est connu à l'évaluation ; il ne
s'agit pas d'une mesure de classification automatique de catégorie.

Seules les questions development dont question, réponse et chaque qrel sont
HUMAN_VALIDATED entrent dans l'évaluation. La CLI exige tout development validé.
Le split test ne participe ni aux recherches ni au réglage ; sa structure reste
contrôlée par le validateur du dataset. Aucune question du jeu réel n'est modifiée.

Une recherche par question/méthode récupère la profondeur maximale évaluée.
Les métriques sont calculées sur des préfixes du même classement pour K=1/3/5/10.
Si le budget de candidats du reranker est inférieur à un K demandé, ce K est
exclu uniquement de cette configuration, sans inventer de résultats.
Le budget reranker par défaut est N=20 ; la profondeur d'évaluation est 10 ;
planned_context_k=5 désigne le plafond de passages préparés pour le LLM.
Les exports distinguent budget, nombre réellement reclassé, profondeur retournée
et UUID du contexte prévu. Le benchmark de classement n'appelle pas le LLM sur
les questions answerable et ne prétend pas lui avoir transmis ces passages.

- Pertinence binaire : grade > 0 pour Hit, Precision, Recall, F1, MRR et AP.
- nDCG : gain 2^grade−1, discount log2(rang+1), idéal trié sur tous les qrels.
- Precision@K divise par K même si la liste contient moins de K passages.
- Recall@K divise par tous les qrels positifs de la question.
- MRR@K vaut 1/premier rang pertinent dans le préfixe, sinon 0.
- AP@K somme Precision@rang sur les rangs pertinents du préfixe, puis divise par
  le nombre total de qrels positifs, sans le remplacer par min(K, total).
  MAP@K est la macro-moyenne des AP@K.
- Les doublons UUID invalident la tentative ; pas de déduplication masquant un défaut.
- Une liste vide réussie donne des métriques de classement nulles.
- Une panne technique produit une erreur et des métriques absentes, jamais une
  liste vide artificielle. Les moyennes de pertinence portent sur les tentatives
  answerable réussies ; effectifs, erreurs et taux d'erreur sont toujours exportés.
- Des changements de corpus, snapshots, contrats modèles, manifeste ou annotations
  invalident l'exécution ; aucun mélange silencieux de versions.
- Moyenne et médiane usuelles ; p95 par nearest rank : élément ceil(0.95*n) trié.
  La latence inclut le premier chargement local. Le temps retrieval est mesuré
  directement autour de la recherche ; reranking et rewriting ont leurs traces.
  Les temps manquants restent absents, sans soustraction approximative.
- Les six questions sans réponse du dataset sont hors métriques de classement,
  selon leur split. L'abstention est évaluée séparément via un callback ou la CLI
  optionnelle réutilisant generate_answer. Sinon : not_evaluated, jamais une
  abstention déduite de l'absence de résultats. Les échecs de génération sont des erreurs.

## Exports et reproductibilité

Cinq fichiers UTF-8 sont créés dans un répertoire neuf ; aucun écrasement :
per_query_results.csv, retrieval_summary.csv, retrieval_results.json,
run_metadata.json et retrieval_errors.csv. Les sorties par défaut se trouvent
sous benchmarks/results/, déjà ignoré par Git.

Les synthèses déclinent méthode/K puis overall, langue FR/EN, catégorie et type.
Les exports conservent les erreurs, fallbacks et tailles d'échantillon. JSON
conserve les réponses retrieval avec scores, textes canoniques et provenance.

Métadonnées : Git HEAD, état du workspace, SHA-256 des sources exécutées non
commitées, manifeste, fichiers d'annotations, versions/hashes documentaires,
snapshots, modèles/révisions/runtimes, paramètres, environnement et date UTC.
configuration_sha256 identifie les paramètres ; la latence et la date ne sont
pas promises identiques entre deux exécutions. Aucun secret de configuration
ou message brut de fournisseur n'est exporté.

Les fixtures portent execution_kind=fixture et validation_status=UNVERIFIED.
Seul un run réel complet sans erreur sur tout development revu peut porter
MEASURED_DEVELOPMENT ; cela reste une mesure de développement, pas une validation
finale sur test. Le script de graphiques refuse les fixtures, runs incomplets et
runs en erreur. Il prépare Recall@K, nDCG@K, MRR@K, latences moyenne/médiane/p95 et
FR/EN à un K commun. Aucun graphique de performances n'a été généré ici.

## Vérification unique des prérequis

| Condition | Constat |
|---|---|
| Docker / Qdrant | Indisponibles |
| Dense | Config et poids de la révision présents dans le cache ; inférence actuelle non exécutée |
| BM25 | Aucun fichier modèle dans le cache configuré |
| CrossEncoder | Config et poids de la révision absents du cache |
| Groq | Clé présente et modèle configuré pris en charge ; aucun appel réel |
| R09 | 50 questions, 63 qrels, 50 réponses encore PENDING_HUMAN_REVIEW |
| Décision | Pas de benchmark réel ; fixtures déterministes uniquement |

Les permissions accordées ne remplacent pas une revue humaine. Aucun modèle
n'a été téléchargé, aucun index réel modifié, aucune réinstallation Docker.
L'extra optionnel evaluation a été déclaré et installé : Matplotlib 3.11.2 et
ses dépendances de graphique. Il n'est pas nécessaire aux tests offline du runner.

## Preuves et clôture technique

| Fonctionnalité | Implémentation | Hors ligne | Réel | Preuves / blocages |
|---|---|---|---|---|
| Dense R10 | Réalisée | Validée | UNVERIFIED actuel | Tests existants ; serveur indisponible |
| BM25 R11a | Réalisée | Validée | UNVERIFIED | Qdrant mémoire ; cache/serveur absents |
| Hybrid R11b | Réalisée | Validée | UNVERIFIED | RRF, snapshots et citations testés |
| CrossEncoder R11c | Réalisée | Validée | UNVERIFIED | Modèle factice ; cache absent, qualité FR non mesurée |
| Rewriting R11c | Réalisée, extractive | Validée | UNVERIFIED | LLM factice, fallback ; aucun appel Groq |
| Runner / métriques R11d | Finalisés | Validés | UNVERIFIED | Cinq méthodes, calculs manuels, isolation test, erreurs et abstention |
| Exports / graphiques | Finalisés | Exports et garde des graphiques testés | Aucune performance réelle tracée | Revue humaine et exécution réelle attendues |

**55 tests ciblés réussis en 12.01 s ; 339 tests complets réussis en 26.03 s.**
Ruff, pip check, git diff --check et validateur R09 passent. Les CSV/JSON de
fixtures ont été créés et relus dans les répertoires temporaires de tests ;
ils ne sont pas des résultats scientifiques du projet.

## Lancement ultérieur

Après revue humaine de development, disponibilité des caches et des snapshots
serveur existants, lancer les cinq configurations :
~~~powershell
& .\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --include-r11c --allow-rewrite-api --cutoffs 1 3 5 10 --context-k 5 --output benchmarks/results/dev-r11d-001
& .\.venv\Scripts\python.exe scripts/plot_retrieval_results.py --input-dir benchmarks/results/dev-r11d-001
~~~
Pour mesurer aussi l'abstention sur les cas development sans réponse, ajouter
--evaluate-abstention --allow-generation-api à la première commande.
Ces options n'autorisent aucun téléchargement ni indexation ; elles autorisent
les appels Groq indiqués. Chaque nouvelle exécution exige un répertoire neuf.
Un run avec erreurs exporte ses erreurs et renvoie un code non nul.

Reproduction locale :
~~~powershell
& .\.venv\Scripts\python.exe -m pip install -e ".[evaluation]"
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m ecommerce_assistant.evaluation.dataset
~~~

Créés : evaluation/results.py, reporting.py, plotting.py,
scripts/plot_retrieval_results.py, tests/test_evaluation_benchmark.py et ce guide.
Modifiés : evaluation/metrics.py, runner.py, scripts/evaluate_retrieval.py,
retrieval/dense.py (champ de durée), advanced.py (mesure), pyproject.toml,
README et les documents de suivi/plan/décisions, evaluation/README.md.

Commit proposé : feat(evaluation): finalize retrieval benchmarking pipeline.
Aucun staging, commit ou push effectué. Prochain jalon proposé : R06 — service
SQL sécurisé et Text-to-SQL, à autoriser séparément.
