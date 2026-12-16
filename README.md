# E-commerce Data & Policy Assistant

Projet AI Engineering de **Jihed Zouaghi et Eya Gharam** : assistant analytique
sur les transactions Olist et les politiques d'une entreprise fictive.

**État : phases 0–3 clôturées ; phase 4 clôturée techniquement hors ligne.
Validation scientifique UNVERIFIED ; R09 reste en revue humaine.**
Le socle, l'import Olist et les
analyses SQL de référence sont implémentés. Le corpus synthétique, l'ingestion,
le registre de versions et la recherche dense Qdrant sont fonctionnels.
L'adaptateur de génération LangChain/Groq est implémenté et validé en réel sur
le scénario R05.1 de retour. Le chat et les outils MCP restent à développer.

Audit de reprise phase 0 le **15 décembre 2026** : **214 tests**, Ruff et
`pip check` passent ; les six analyses SQL correspondent aux calculs CSV et la
base Olist est intègre. Docker Compose est valide, mais le moteur Docker et le
Qdrant local ne sont pas disponibles lors de ce contrôle. La recherche Qdrant
réelle reste attestée uniquement par le scénario daté R05.1. Voir la
[matrice de conformité actualisée](docs/PROJECT_AUDIT.md) et la
[roadmap](docs/ROADMAP.md).

R10 ajoute les versions Transformers/tokenizers au contrat dense et invalide
l'empreinte du snapshot en cas de changement ; les collections précédentes ne sont
pas supprimées. Après R10, **217 tests** passent. La migration sur le serveur
Qdrant réel reste à vérifier lorsque Docker sera disponible.

**R09 préparé et corrigé à titre de propositions** : 50 questions candidates,
63 qrels ancrés aux 32 passages actifs,
50 réponses proposées, toutes en attente de validation humaine. Le jeu est partagé
entre développement/test (30/20) et français/anglais (25/25) ; aucune baseline
n'est publiée. Les marqueurs `?` littéraux sont traités sans prétendre récupérer
des octets perdus ; les propositions et leur avant/après sont documentés dans
[le relevé d'encodage](evaluation/review/R09_ENCODING_PROPOSALS.md). Voir le
[guide d'annotation](evaluation/README.md), la
[fiche de revue des 50 questions](evaluation/review/R09_HUMAN_REVIEW.md) et les
[questions candidates](evaluation/data/questions.json).

Jalon **3D hors ligne** réalisé : contrat `AnswerDraft` → validation des citations
→ `StructuredAnswer`, avec abstention et erreurs structurées. **137 tests réussis**,
dont 47 nouveaux cas lors de R04a. Voir les
[schémas, exemples et limites](docs/STRUCTURED_ANSWERS.md).

**R04b réalisé** : prompt LangChain versionné, adaptateur Groq configurable,
JSON Schema strict, contexte borné, erreurs/retries limités et validation
obligatoire par `assemble_answer`. Le blocage initial de clé est résolu en R05.1.
Voir [installation, tests et smoke test explicite](docs/GROQ_GENERATION.md).
Validation locale après R09 : **231 tests réussis** ; Ruff et `pip check` passent.

**R05.1 VALIDATED sur le scénario documentaire** : Qdrant réel (32 points),
modèle dense en cache et Groq réels. Après diagnostic d'un extrait reformaté,
le modèle sélectionne désormais un UUID de passage ; l'application conserve
exactement sa source et la valide. Retest : `answered`, 14 jours calendaires,
citation RET-01 v1.0.0. La qualité linguistique et la faithfulness globale restent
à évaluer ; voir [les preuves et limites](docs/R05_VALIDATION.md).

**R11a implémenté hors ligne** : FastEmbed BM25 avec snapshots/alias sparse séparés,
filtres et citations canoniques. Les tests Qdrant en mémoire passent ; l'intégration
au serveur réel reste UNVERIFIED, aucun benchmark n'est publié ; la suite compte
**261 tests réussis**. Voir le
[guide BM25](docs/SPARSE_RETRIEVAL.md).

**R11b implémenté hors ligne** : modes Dense/BM25/Hybrid, fusion RRF configurable,
validation d'un corpus logique commun, traces de rang/score et intégration au même
assemblage RAG. Les tests utilisent Qdrant en mémoire et des encodeurs factices ;
Docker/Qdrant réel reste inaccessible. Voir le
[guide Hybrid Retrieval](docs/HYBRID_RETRIEVAL.md) et le
[rapport de consolidation](docs/R11B_REPORT.md). Vérification finale : **301 tests
réussis**, Ruff, pip check et validateur R09 valides. Aucun score R09 n'est publié.

Clôture : [rapport et matrice académique](docs/PHASE3_CLOSURE.md),
[plan retrieval de phase 4](docs/PHASE4_PLAN.md),
[conception SQL/MCP/agent de phase 5](docs/AGENT_DESIGN.md) et
[checkpoint Git publié](docs/GIT_CHECKPOINT.md). L'ordre phase 4 retrieval /
phase 5 agent est conservé. R09 attend la revue du groupe ; R11c est le prochain
jalon autorisé à proposer.

La présentation FR/EN expose un avis de démonstration calculé depuis les citations
canoniques. Le prompt v3 précise langue et concision ; sa qualité réelle reste
UNVERIFIED, sans nouvel appel Groq lors de la clôture. `GROQ_RESPONSE_LANGUAGE`
accepte `auto`, `fr` ou `en` ; le script de vérification propose `--language fr|en`.

## Prérequis

- Python 3.12 recommandé (plage déclarée : 3.11 à 3.13).
- Git ; Docker Desktop avec moteur Linux démarré et Docker Compose v2 pour Qdrant.
- Une clé Groq sera nécessaire en phase RAG, pas pour les tests actuels.

## Installation sous Windows

Depuis la racine, dans PowerShell :

```powershell
# Uniquement si aucun environnement n'existe :
py -3.12 -m venv .venv

& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env  # uniquement si .env n'existe pas
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe scripts/check_environment.py
```

L'activation du venv n'est pas obligatoire. Si `py` n'existe pas, utilisez le chemin
de votre installation Python pour créer le venv. Dans le workspace audité, le
venv Python 3.12.10 existe déjà ; son exécution nécessite un accès WindowsApps
que le bac à sable Codex peut bloquer.

`pyproject.toml` centralise les dépendances. `requirements.txt` installe le socle,
les outils de développement, l'extraction documentaire, le client Qdrant pour les
tests hors ligne et l'adaptateur LangChain/Groq. Il n'installe pas les modèles
d'embeddings et aucun appel Groq n'est lancé par les tests. L'extra `ai` regroupe
des dépendances prévues qui ne sont pas encore validées ensemble :

```powershell
# À exécuter lors des jalons concernés, après validation :
& .\.venv\Scripts\python.exe -m pip install -e ".[ai,dev]"
```

Les plages de versions ne constituent pas un verrouillage exact. Un fichier
`requirements-phase1.lock.txt` et `requirements-phase3b.lock.txt` conservent les relevés
précédents. Le relevé actuel est `requirements-phase3c.lock.txt`. Installer d'abord
PyTorch CPU comme indiqué dans [le guide dense](docs/DENSE_RETRIEVAL.md), puis utiliser
`pip install -r requirements-phase3c.lock.txt` et `pip install --no-deps -e .`.
Ces relevés ont été générés sur Windows/Python 3.12 ; la reproduction distante
reste à confirmer. La pile IA complète reste à résoudre et tester.

## Qdrant local

```powershell
docker compose config --quiet
docker compose up -d qdrant
Invoke-RestMethod http://localhost:6333/healthz
```

Le démarrage télécharge l'image si nécessaire. Qdrant a été vérifié pendant le
jalon R05.1 ; lors de l'audit du 15 décembre 2026, le moteur Docker Desktop est
inaccessible et le service local ne répond pas.
Qdrant est exposé uniquement sur l'interface locale, port 6333, et persiste
dans un volume Docker. L'image est versionnée et configurable via `.env`.
Si le port change, adaptez aussi `QDRANT_URL`. `docker compose down` arrête le service
en conservant le volume. Ne supprimez pas le volume sans décision explicite.

## Configuration et sécurité

Les variables d'environnement priment sur `.env`, puis viennent les valeurs par
défaut. Lancez les commandes depuis la racine : les chemins relatifs et `.env`
sont résolus depuis le dossier courant. Aucune clé n'est requise pour importer
le package. Les secrets sont masqués par `SecretStr`, mais ne journalisez jamais
de configuration complète. Les erreurs de validation brutes peuvent contenir
des valeurs d'entrée : le script de vérification les masque.

Ne versionnez ni `.env`, ni CSV Olist, ni bases SQLite, ni caches de modèles.
Les futurs documents synthétiques pourront être versionnés sous `data/policies/`.
N'affirmez jamais qu'ils constituent des politiques officielles Olist.

## Organisation et suite

- `src/ecommerce_assistant/` : package de données, ingestion, embeddings denses et
  sparse, retrieval, réponses structurées et génération documentaire.
- `scripts/` : préparation/validation des données, ingestion, indexation,
  recherche et vérifications CLI.
- `tests/` : tests hors ligne de configuration, données, ingestion, retrieval,
  citations et adaptateur de génération.
- `docs/` : architecture, décisions, plan et résultats de vérification.
- `.github/workflows/tests.yml` : CI proposée Windows/Linux, à exécuter sur GitHub.

Le MVP visé reliera Streamlit, LangChain/Groq, un client et un serveur MCP réels,
SQLite et Qdrant. Voir [l'architecture](docs/ARCHITECTURE.md),
[le plan](docs/PROJECT_PLAN.md), [les décisions](docs/DECISIONS.md) et
[l'avancement](docs/PROGRESS.md).

## Préparer les données Olist

Télécharger les neuf CSV du [dataset Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
et les extraire dans `data/raw/olist/`. Ces fichiers sont déjà présents dans le
workspace audité en phase 2. Puis :

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_olist.py
& .\.venv\Scripts\python.exe scripts/validate_olist_analytics.py
```

La base est créée dans `data/processed/olist/olist.sqlite3`, accompagnée d'un rapport
de qualité et d'une validation des six analyses SQL par calcul indépendant sur CSV.
Les sorties existantes ne sont jamais écrasées ; si le run existe déjà, consultez
ses rapports ou utilisez un nouveau dossier avec `--output-dir`, puis `--run-dir`
pour la validation. Le brut est conservé et contrôlé par SHA-256.

Voir [le schéma et la procédure complète](docs/DATA_SCHEMA.md) et
[les mesures de qualité observées](docs/DATA_QUALITY.md). Le futur outil MCP SQL
avec validation de requêtes générées n'est pas encore implémenté.

## Premières sources documentaires

Les huit politiques fictives DemoShop sont sous `data/policies/`. Le catalogue
déclare leur identité, catégorie, version, langue et date d'effet. Chaque document
indique son caractère synthétique et comporte des sections pour les futures citations.
Ces textes ne décrivent pas les conditions historiques Olist.

```powershell
& .\.venv\Scripts\python.exe scripts/validate_policies.py
& .\.venv\Scripts\python.exe scripts/ingest_policies.py
```

Le premier script valide les sources MD/TXT/PDF. Le second découpe avec LangChain
et synchronise un registre SQLite séparé, avec versions historiques et passages actifs.
Le corpus actuel donne 32 chunks ; une seconde ingestion les réutilise sans doublon.
Les PDF scannés sans texte et chiffrés sont refusés ; aucun OCR n'est implémenté.
Ces scripts ne créent pas d'index vectoriel. Pour comprendre les règles de versions,
la provenance et la suite, lire [le parcours RAG](docs/RAG_WALKTHROUGH.md).
## Recherche dense : retrouver les preuves

Installer l'extra `retrieval` après PyTorch CPU, puis :

```powershell
& .\.venv\Scripts\python.exe -m pip install -e '.[dev,documents,retrieval]'
docker compose up -d qdrant
& .\.venv\Scripts\python.exe scripts/index_policies.py --download-model
& .\.venv\Scripts\python.exe scripts/search_policies.py 'How long do I have to request a return?' --k 3
```

Le premier téléchargement est explicite ; les recherches lisent ensuite le cache.
Le corpus donne 32 passages en 384 dimensions. Le script retourne leurs textes,
scores cosinus et citations, sans rédiger de réponse. Un index obsolète est refusé :
réingérer puis relancer `index_policies.py` après une modification des sources.
Les anciennes collections sont conservées pour l'audit et exclues de la recherche
active par bascule d'alias. Voir [le guide et les résultats observés](docs/DENSE_RETRIEVAL.md).
L'adaptateur de réponses citées LangChain/Groq est implémenté ; voir
[la procédure et les limites](docs/GROQ_GENERATION.md). Le scénario réel R05.1
a été validé le 19 novembre 2026 sur une question documentaire. La qualité
générale, le prompt v3 et les benchmarks restent à évaluer ; Qdrant n'est pas
disponible dans l'environnement lors de l'audit du 15 décembre.

Référence pédagogique : [AI-Engineering-Course](https://github.com/Nadjib23/AI-Engineering-Course).

## Hybrid Retrieval — Dense, BM25 et RRF

Le service R11b recherche dans les snapshots dense et sparse déjà publiés. Il ne
crée ni ne modifie les index. Installer les deux extras concernés, démarrer Qdrant
et lancer une recherche après vérification des caches locaux :

```powershell
& .\.venv\Scripts\python.exe -m pip install -e ".[retrieval,sparse]"
docker compose up -d qdrant
& .\.venv\Scripts\python.exe scripts\search_hybrid_policies.py `
  "How long do I have to request a return?" --method hybrid --k 5 `
  --dense-candidates 10 --sparse-candidates 10 --rrf-constant 60
```

Le script prend en charge `--method dense|sparse|hybrid`, les filtres documentaires,
K final, la profondeur des deux listes et la constante RRF. Les appels utilisent
le cache de modèles en local et ne téléchargent pas de modèle. L’évaluation
[`scripts/evaluate_retrieval.py`](scripts/evaluate_retrieval.py) compare uniquement
les annotations development entièrement `HUMAN_VALIDATED`; elle refuse l’état R09
actuel et ne lit pas le split test. Le guide détaille l’intégration, les commandes
de vérification et les limites : [HYBRID_RETRIEVAL.md](docs/HYBRID_RETRIEVAL.md).

**R11c implémenté hors ligne** : CrossEncoder CPU lazy/local-only (20 candidats,
5 passages), réécriture LangChain/Groq extractive optionnelle, traces et fallback,
question originale conservée pour le reranker et la génération. **326 tests
réussis** ; modèles réels, Groq rewriting et serveur Qdrant UNVERIFIED.
Voir le [rapport, les limites FR/EN et les commandes](docs/RERANKING_REWRITING.md).
Aucun benchmark R09 ni appel Groq réel ; prochaine étape proposée : R11d.

**R11d terminé** : runner à cinq configurations, exports CSV/JSON, synthèses
FR/EN/catégorie/type, erreurs et abstention séparées ; graphiques réservés aux
résultats réels complets. **339 tests passent**. Aucun benchmark réel exécuté :
Docker/Qdrant, caches BM25/CrossEncoder et revue humaine restent bloquants.
Voir [clôture technique, matrice et commandes](docs/RETRIEVAL_BENCHMARK.md).
Prochain jalon proposé : R06 — SQL sécurisé/Text-to-SQL, non commencé.
