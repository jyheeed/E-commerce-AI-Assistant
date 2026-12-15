# E-commerce Data & Policy Assistant

Projet AI Engineering de **Jihed Zouaghi et Eya Gharam** : assistant analytique
sur les transactions Olist et les politiques d'une entreprise fictive.

**État : phases 0–3 clôturées sur leurs critères convenus ; phase 4 préparée, à valider.**
Le socle, l'import Olist et les
analyses SQL de référence sont implémentés. Le corpus synthétique, l'ingestion,
le registre de versions et la recherche dense Qdrant sont fonctionnels.
L'adaptateur de génération LangChain/Groq est implémenté et validé en réel sur
le scénario R05.1 de retour. Le chat et les outils MCP restent à développer.

Audit de reprise du **19 novembre 2026** : **90 tests hors ligne réussis** après
correction de la détection des snapshots denses incomplets ou altérés hors filtre.
Le moteur Docker était inaccessible lors de cet audit ; la recherche Qdrant réelle
n'a pas été revalidée pendant cet audit. Voir la
[matrice de conformité et les preuves](docs/PROJECT_AUDIT.md), puis la
[roadmap priorisée](docs/ROADMAP.md).

Jalon **3D hors ligne** réalisé : contrat `AnswerDraft` → validation des citations
→ `StructuredAnswer`, avec abstention et erreurs structurées. **137 tests réussis**,
dont 47 nouveaux cas lors de R04a. Voir les
[schémas, exemples et limites](docs/STRUCTURED_ANSWERS.md).

**R04b réalisé** : prompt LangChain versionné, adaptateur Groq configurable,
JSON Schema strict, contexte borné, erreurs/retries limités et validation
obligatoire par `assemble_answer`. Le blocage initial de clé est résolu en R05.1.
Voir [installation, tests et smoke test explicite](docs/GROQ_GENERATION.md).
Validation locale actuelle : **214 tests réussis** ; Ruff et `pip check` passent.

**R05.1 VALIDATED sur le scénario documentaire** : Qdrant réel (32 points),
modèle dense en cache et Groq réels. Après diagnostic d'un extrait reformaté,
le modèle sélectionne désormais un UUID de passage ; l'application conserve
exactement sa source et la valide. Retest : `answered`, 14 jours calendaires,
citation RET-01 v1.0.0. La qualité linguistique et la faithfulness globale restent
à évaluer ; voir [les preuves et limites](docs/R05_VALIDATION.md).

Clôture : [rapport et matrice académique](docs/PHASE3_CLOSURE.md),
[plan retrieval de phase 4](docs/PHASE4_PLAN.md),
[conception SQL/MCP/agent de phase 5](docs/AGENT_DESIGN.md) et
[checkpoint Git proposé](docs/GIT_CHECKPOINT.md). L'ordre phase 4 retrieval /
phase 5 agent est conservé. Aucune implémentation majeure de phase 4 commencée.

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
les outils de développement, l'extra `documents` (pypdf et splitters LangChain)
et le client Qdrant pour les tests hors ligne, sans modèle d'embeddings.
L'extra `ai` décrit la pile des prochaines phases :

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

Le démarrage télécharge l'image si nécessaire ; il a été vérifié pendant le jalon 3C.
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

- `src/ecommerce_assistant/` : package et configuration validée.
- `scripts/` : vérification locale sans accès réseau.
- `tests/` : tests hors ligne de configuration, import et analyses SQL.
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
L'adaptateur de réponses citées LangChain/Groq est désormais implémenté ; voir
[la procédure et les limites](docs/GROQ_GENERATION.md). La prochaine étape R05
validera une génération réelle, actuellement UNVERIFIED faute de clé locale.

Référence pédagogique : [AI-Engineering-Course](https://github.com/Nadjib23/AI-Engineering-Course).
