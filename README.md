# E-commerce Data & Policy Assistant

Projet AI Engineering de **Jihed Zouaghi et Eya Gharam** : assistant analytique
sur les transactions Olist et les politiques d'une entreprise fictive.

**État : phases 0–2 réalisées ; phase 3 en cours.** Le socle, l'import Olist et les
analyses SQL de référence sont implémentés. Le corpus de politiques synthétiques,
la lecture MD/TXT/PDF, le découpage et le registre de versions sont prêts.
Le chat, les outils MCP et la recherche
documentaire restent à développer.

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
les outils de développement et l'extra `documents` (pypdf et splitters LangChain).
L'extra `ai` décrit la pile des prochaines phases :

```powershell
# À exécuter lors des jalons concernés, après validation :
& .\.venv\Scripts\python.exe -m pip install -e ".[ai,dev]"
```

Les plages de versions ne constituent pas un verrouillage exact. Un fichier
`requirements-phase1.lock.txt` conserve le relevé initial. Le relevé actuel est
`requirements-phase3b.lock.txt` : réinstaller avec
`pip install -r requirements-phase3b.lock.txt`, puis `pip install --no-deps -e .`.
Ces relevés ont été générés sur Windows/Python 3.12 ; la reproduction distante
reste à confirmer. La pile IA complète reste à résoudre et tester.

## Qdrant local

```powershell
docker compose config --quiet
docker compose up -d qdrant
Invoke-RestMethod http://localhost:6333/healthz
```

Le démarrage télécharge l'image si nécessaire ; il n'est pas exécuté pendant ce
jalon. Qdrant est exposé uniquement sur l'interface locale, port 6333, et persiste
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
La prochaine étape ajoutera embeddings et Qdrant, puis les réponses citées avec Groq.

Référence pédagogique : [AI-Engineering-Course](https://github.com/Nadjib23/AI-Engineering-Course).
