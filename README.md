# E-commerce Data & Policy Assistant

Projet académique de **Jihed Zouaghi et Eya Gharam**. L’application interroge les données historiques Olist et les politiques **fictives** DemoShop avec des preuves SQL et des citations documentaires vérifiables.

**Livraison technique locale du 17 décembre 2026 : 378 tests réussis.**
SQL sécurisé, MCP stdio réel, LangGraph, LangChain/Groq et les cinq pages Streamlit sont implémentés. Les modèles dense/BM25/CrossEncoder et le retrieval ont été exécutés sur **Qdrant local persistant de démonstration**. Docker/Qdrant Server reste indisponible. Des scénarios Groq réels ont abouti ; ils ne constituent pas un benchmark scientifique.

**Le projet n’est pas encore clôturé scientifiquement** : les annotations humaines et les benchmarks finaux restent à réaliser. Aucun score de qualité n’est inventé. Le budget autorisé de validation Groq est consommé : **20/20 appels**, erreurs initiales comprises. L’interface démarre sans API.

## Lancer dans le workspace existant

```powershell
& .\scripts\run_app.ps1
```

Ouvrir **http://127.0.0.1:8501**. Conserver « Qdrant local persistant — démonstration » et laisser « Activer les appels Groq » décoché. L’agent utilise alors un routage explicite, un catalogue SQL et des extraits documentaires ; ce mode ne simule pas une génération LLM.

## Installer sur un nouveau poste

Python 3.12 recommandé. Les versions déclarées sont dans [pyproject.toml](pyproject.toml), l’environnement réellement testé dans [le relevé de dépendances](docs/evidence/ENVIRONMENT.json).

```powershell
& .\scripts\setup.ps1
# Téléchargement explicite des modèles existants si nécessaire :
& .\scripts\setup.ps1 -DownloadModels
```

Le script préserve un fichier `.env` existant. Renseigner une clé Groq localement uniquement si une nouvelle utilisation API est autorisée. Les neuf CSV Olist doivent être fournis séparément depuis [Kaggle Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) dans `data/raw/olist`.

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_olist.py
& .\.venv\Scripts\python.exe scripts/validate_olist_analytics.py
& .\.venv\Scripts\python.exe scripts/ingest_policies.py
& .\.venv\Scripts\python.exe scripts/prepare_demo_index.py --confirm-indexing
& .\.venv\Scripts\python.exe scripts/verify_mcp.py --local-path data/processed/qdrant_demo --search
& .\scripts\run_app.ps1
```

Ne pas relancer `prepare_olist.py` sur une sortie déjà créée : elle est protégée contre l’écrasement. Le [guide de reproduction](docs/REPRODUCTION.md) décrit aussi le backend Qdrant Server et les évaluations, bloquées tant que les annotations ne sont pas validées.

## Architecture et pages

```mermaid
flowchart TD
    U[Utilisateur] --> UI[Streamlit]
    UI --> G[LangGraph typé et borné]
    G --> C[Client MCP officiel]
    C -->|stdio| S[Serveur MCP officiel]
    S --> SQL[run_sql : SQLite lecture seule]
    S --> SC[explain_schema : dictionnaire métier]
    S --> R[search_policies : Dense / BM25 / RRF / CrossEncoder]
    R --> Q[Qdrant : snapshots versionnés]
    G --> L[LangChain / Groq optionnel]
    L --> V[Validation canonique des citations]
    V --> UI
```

| Page | Fonction |
|---|---|
| AI Assistant | Conversation FR/EN, quatre routes, résultats SQL et citations dépliables |
| Business Analytics | Huit analyses réelles via MCP, filtres, tableaux et graphiques Plotly |
| Document Explorer | Huit politiques fictives, versions, 32 passages, provenance et alias |
| Agent Monitoring | Route, outils, statut, latence et erreurs de session |
| Evaluation Dashboard | Exports expérimentaux réels ; « Non évalué » en leur absence |

Les fichiers sources sont dans `src/ecommerce_assistant/`. `app.py` est seulement le point d’entrée. Les résultats SQL historiques et les règles DemoShop restent deux preuves distinctes : toute réponse hybride annonce un scénario de démonstration.

## Sécurité et reproductibilité

SQLGlot valide le sous-ensemble analytique et les tables/colonnes/fonctions. SQLite ajoute une connexion en lecture seule, `query_only`, un authorizer et des plafonds de ressources. Le client MCP n’envoie pas la clé Groq au serveur. Les modèles ne se téléchargent pas à l’import ni pendant les tests hors ligne. Le registre documentaire est séparé de la base Olist.

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe scripts/check_environment.py
git diff --check
```

Dernière vérification complète : **378 tests en 45,88 s**, Ruff et `pip check` valides ; intégrité SQLite `ok`, aucune violation de clés étrangères, six analyses concordantes avec les CSV, fichier de base inchangé. Les ajustements de livraison ultérieurs sont consignés dans [PROGRESS](docs/PROGRESS.md).

## Livrables et limites

- [Rapport technique : 23 sections](docs/FINAL_REPORT.md).
- [Bilan de mission et matrice des preuves](docs/FINAL_DELIVERY.md).
- [Installation, revue humaine et benchmarks](docs/REPRODUCTION.md).
- [Présentation HTML : 14 diapositives](docs/presentation/index.html), navigable au clavier et imprimable ; [source éditable](docs/presentation/slides.json).
- [Scénario de soutenance et secours sans API](docs/DEMONSTRATION.md).
- [Preuves expurgées de la validation locale](docs/evidence/FINAL_VALIDATION.json).
- [SQL sécurisé](docs/SQL_SECURITY.md), [MCP](docs/MCP_PROTOCOL.md), [LangGraph](docs/LANGGRAPH_AGENT.md), [benchmark retrieval](docs/RETRIEVAL_BENCHMARK.md).

Les 50 questions R09, 63 qrels et 50 réponses proposées attendent la revue des deux membres du groupe. Vingt cas agent supplémentaires restent candidats. Il n’existe pas encore de comparaison scientifique permettant de désigner une meilleure méthode. Le navigateur automatisé était bloqué par l’environnement : le chargement des cinq pages a été testé avec Streamlit AppTest et le serveur HTTP a répondu 200, mais la vérification visuelle manuelle reste à faire. Aucun push n’a été effectué pendant cette mission finale.
