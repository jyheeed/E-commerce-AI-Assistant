# Reproduire l’application et les expériences

Exécuter les commandes PowerShell depuis la racine du dépôt. Python 3.12 est l’environnement recommandé ; les versions effectivement mesurées sont dans [ENVIRONMENT.json](evidence/ENVIRONMENT.json). Ce relevé n’est pas un lock universel : PyTorch CPU et les roues disponibles doivent être adaptés au système cible.

## Installation et données

```powershell
& .\scripts\setup.ps1
& .\.venv\Scripts\python.exe scripts/check_environment.py
```

Le script installe les extras déclarés dans `requirements-app.txt` et crée `.env` uniquement s’il est absent. Ne jamais copier une vraie clé dans les documents, Git ou une capture. Les tests hors ligne n’ont pas besoin de clé.

Télécharger séparément les neuf CSV du [dataset Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) et les placer dans `data/raw/olist`. Ne pas les ajouter à Git.

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_olist.py
& .\.venv\Scripts\python.exe scripts/validate_olist_analytics.py
& .\.venv\Scripts\python.exe scripts/validate_policies.py
& .\.venv\Scripts\python.exe scripts/ingest_policies.py
```

Si `data/processed/olist` contient déjà une importation, le premier script refuse de l’écraser. Conserver cette base ou préparer une nouvelle sortie avec `--output-dir`, la valider avec `--run-dir` et ajuster `SQLITE_PATH` dans l’environnement. L’ingestion documentaire est idempotente ; une modification sémantique exige une version nouvelle dans le manifeste.

## Modèles et Qdrant local persistant

Le premier téléchargement est explicite et peut être long :

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_demo_models.py --download-authorized
& .\.venv\Scripts\python.exe scripts/prepare_demo_index.py --confirm-indexing
& .\.venv\Scripts\python.exe scripts/verify_mcp.py --local-path data/processed/qdrant_demo --search
```

L’indexation publie les snapshots dense et sparse de tout le registre actif, puis leurs alias. Les collections précédentes sont conservées. Les révisions des modèles et versions d’inférence entrent dans le contrat du snapshot ; si ces versions changent, réindexer avant de rechercher.

Qdrant local persistant est un backend de démonstration, pas un serveur concurrent. Ne pas ouvrir simultanément plusieurs processus de recherche sur le même dossier : fermer les autres explorateurs/benchmarks avant une opération. Les consultations successives de l’application ouvrent et ferment les sessions nécessaires.

L’interface sélectionne ce backend par défaut. Un script accepte `--local-path` lorsqu’indiqué ; le serveur MCP enfant reçoit cette configuration du client, sans la clé Groq. Aucune installation Docker n’est nécessaire pour ce mode.

## Variante Qdrant Server

Cette variante n’a pas été validée pendant la mission finale, le moteur Docker étant inaccessible. Sur un poste fonctionnel :

```powershell
docker compose config --quiet
docker compose up -d qdrant
& .\.venv\Scripts\python.exe scripts/index_policies.py --download-model
& .\.venv\Scripts\python.exe scripts/index_sparse_policies.py --help
```

Suivre [SPARSE_RETRIEVAL.md](SPARSE_RETRIEVAL.md) pour l’indexation sparse et [DENSE_RETRIEVAL.md](DENSE_RETRIEVAL.md) pour les snapshots. Lancer ensuite `scripts/verify_mcp.py --search` sans `--local-path` et décocher le backend local dans l’interface. Laisser `QDRANT_LOCAL_PATH` absent de `.env` pour cette variante. Ne jamais supprimer les volumes ou collections pour contourner un échec.

## Lancement et contrôles

```powershell
& .\scripts\run_app.ps1
# Autre terminal :
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
git diff --check
```

Le serveur répond sur http://127.0.0.1:8501 ; sa santé est disponible sur `/_stcore/health`. Le client démarre lui-même le serveur MCP stdio. Le démarrage indépendant `python -m ecommerce_assistant.mcp_server` attend un client MCP et n’est pas une console interactive.

`scripts/verify_release.py` rassemble les vérifications de livraison, l’intégrité et la comparaison CSV ; il suppose la base, les CSV, une preuve MCP locale déjà créée et l’application démarrée. Ses résultats restent dans `.cache/final_validation`. Il ne déclenche pas de nouvel appel Groq.

## Revue humaine obligatoire

État conservé : 50 questions, 63 qrels et 50 réponses R09 en attente. Les propositions d’encodage ne deviennent pas automatiquement des annotations approuvées. Les formulaires livrés sont des instantanés ; générer deux nouveaux fichiers après un clone ou une correction afin de contrôler les octets réellement relus :

```powershell
& .\.venv\Scripts\python.exe scripts/review_annotations.py --export evaluation/review/Jihed_session2.csv
& .\.venv\Scripts\python.exe scripts/review_annotations.py --export evaluation/review/Eya_session2.csv
```

Les deux membres relisent indépendamment chaque question, sa réponse et **tous ses qrels** en consultant [la fiche détaillée](../evaluation/review/R09_HUMAN_REVIEW.md), les JSON et les passages sources. Dans leur CSV, ils renseignent `reviewer`, `decision=APPROVED` seulement après vérification complète, et leurs remarques. Une désapprobation exige une correction des JSON puis une nouvelle exportation et deux nouvelles revues ; ne pas approuver en masse par script.

```powershell
& .\.venv\Scripts\python.exe scripts/review_annotations.py --apply evaluation/review/Jihed_session2.csv evaluation/review/Eya_session2.csv --confirm-human-review
```

Le script refuse les instantanés périmés, identifiants incomplets et approbations sans deux noms distincts ; il sauvegarde les annotations avant modification et refuse d’écraser une sauvegarde. Il n’a pas été appliqué au jeu réel pendant la mission.

Les 20 cas de `evaluation/data/agent_cases.json` demandent aussi une double revue de la route, des outils attendus, des abstentions et du SQL de référence. Consigner les deux noms et les corrections dans une fiche de revue distincte, puis mettre `human_review_status` à `HUMAN_VALIDATED` uniquement pour les cas effectivement validés. Le runner ne peut pas certifier l’identité d’un humain ; c’est une responsabilité de protocole. Préserver les splits.

## Benchmarks après revue et nouveau budget

**Ne pas exécuter les options API avec l’autorisation déjà consommée de 20 appels.** Les caps des scripts sont des garde-fous par exécution, pas une nouvelle autorisation ni un compteur global multi-programmes. Le propriétaire doit fixer un nouveau budget total avant toute campagne ; le retrieval avec rewriting n’a pas de cap global partagé.

Commencer par le développement et un nouveau dossier de sortie :

```powershell
# Trois méthodes, sans API de génération :
& .\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --local-path data/processed/qdrant_demo --output benchmarks/results/retrieval_dev
# Les cinq configurations nécessitent un nouveau budget rewriting :
& .\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --local-path data/processed/qdrant_demo --include-r11c --allow-rewrite-api --output benchmarks/results/retrieval_dev5
& .\.venv\Scripts\python.exe scripts/plot_retrieval_results.py --input-dir benchmarks/results/retrieval_dev5
# Sans API, mesure uniquement le catalogue/routage déterministe :
& .\.venv\Scripts\python.exe scripts/evaluate_agent.py --local-path data/processed/qdrant_demo --output benchmarks/results/agent_catalog_dev
```

Pour la génération, quatre systèmes par question, avec un appel juge supplémentaire par système si `--judge`. Le plafond ci-dessous est un exemple **à autoriser séparément** :

```powershell
& .\.venv\Scripts\python.exe scripts/evaluate_generation.py --allow-api --judge --limit 2 --max-api-calls 16 --local-path data/processed/qdrant_demo --output benchmarks/results/generation_pilot
```

Ce pilote de deux questions ne suffit pas à une conclusion scientifique. Pour l’agent live, ajouter `--allow-api --max-api-calls N` avec une valeur explicitement autorisée et suffisante pour la sélection entière. Les erreurs consomment aussi des appels.

Le retrieval exporte JSON/CSV et graphiques ; la génération exporte scores par système, preuves et formulaire de revue du juge ; l’agent exporte résultats, matrice de confusion et métriques. Les métriques non calculables restent nulles. Les graphes du retrieval refusent les fixtures et exécutions incomplètes.

Après choix sur développement, figer les paramètres et conserver `run_metadata.json`. Pour chaque runner, le test exige `--split test --frozen-config chemin/vers/developpement/run_metadata.json`, les mêmes paramètres applicables et un nouveau dossier de sortie. Ne pas sélectionner une variante sur le test. Les gardes automatiques ne remplacent pas le gel documentaire ni une revue du protocole. Le fichier de paramètres gelés et les trois campagnes finales restent à produire.

Pour le juge, confronter ses affirmations et verdicts dans `generation_results.json` aux sources, puis compléter le formulaire exporté. Compléter les labels `human_supported=true|false` et `reviewer` pour chaque affirmation. Exécuter ensuite `scripts/evaluate_judge_agreement.py --review chemin/judge_human_review.csv --output chemin/accord.json` : le script refuse les avis incomplets et calcule accord brut et kappa sur les paires booléennes comparables. Un score lexical élevé et une citation syntaxiquement valide ne suffisent pas à approuver la factualité.

## Vérification humaine de livraison

Parcourir les cinq pages dans un navigateur, contrôler lisibilité et filtres, exécuter le [scénario sans API](DEMONSTRATION.md), examiner les citations, puis relire les supports. Cette étape visuelle n’a pas été exécutée par l’automatisation bloquée. Le rapport final indique encore explicitement les benchmarks non exécutés ; le compléter seulement avec des exports mesurés.
