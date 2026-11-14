# Avancement

Checkpoint Git demandé par l'utilisateur : l'avancement a été réparti en cinq
commits thématiques créés lors de cette session de publication. Les mentions
« aucun commit » dans les comptes rendus ci-dessous décrivent l'état historique
avant ce checkpoint, pas l'état Git actuel. Les commits ne sont pas antidatés.

Date de l'audit : 13 novembre 2026 (Europe/Paris).

## Phase 0 — Audit réalisé

- Workspace initial : uniquement `.git` et `.venv`, aucun code existant.
- Git 2.47.1.windows.2 ; branche main sans commit. Aucun push réalisé.
- Venv existant : Python 3.12.10 ; seul pip 25.0.1 installé au départ.
- `python` et `py` ne sont pas accessibles dans le PATH du bac à sable.
- L'exécutable du venv fonctionne avec l'accès adapté à WindowsApps.
- Docker CLI 28.3.2 et Compose v2.39.1-desktop.1 disponibles hors restriction.
- Moteur Docker inaccessible : named pipe dockerDesktopLinuxEngine absent.
- README et dépendances du cours consultés ; scripts labs non accessibles via navigateur.

## Phase 1 — Socle vérifié, passage à la phase 2 autorisé par l'utilisateur

Créés : configuration Pydantic, packaging minimal et extra IA planifié,
`.env.example`, exclusions Git, Compose Qdrant local, tests de configuration,
script de vérification hors ligne, workflow CI proposé et documentation.

| Vérification exécutée | Résultat observé |
|---|---|
| Installation `pip install -r requirements.txt` | Réussie dans le venv existant |
| `pip check` | Aucune dépendance incompatible détectée dans le socle installé |
| `ruff check .` | Tous les contrôles passent |
| `pytest -q` | 10 tests réussis en 0,49 s |
| `python scripts/check_environment.py` | Statut ok ; Python 3.12.10, SQLite 3.49.1, Pydantic 2.14.3 |
| `docker compose config --quiet` | Code retour 0 |
| `git check-ignore` sur secrets, venv et données | Chemins exclus ; `.env.example` reste visible |

Les commandes Python et Docker ont nécessité une exécution autorisée hors
restrictions du bac à sable. `requirements-phase1.lock.txt` enregistre les versions
exactes des dépendances installées, sans chemin local ni package éditable.
La CI distante, le démarrage de Qdrant et la pile IA ne sont pas encore vérifiés.
Le verrouillage a été généré sous Windows/Python 3.12 ; une reproduction sur un
second environnement reste à confirmer. Aucun benchmark n'a été lancé.

## Limites à la fin de la phase 1 (historique)

Aucun pipeline Olist, RAG, serveur MCP, agent, UI ou benchmark implémenté.
Aucun dataset ni modèle téléchargé. Aucun résultat expérimental produit.
L'exécution de Qdrant attend un moteur Docker Desktop opérationnel.
La phase 2 attend la validation explicite de l'utilisateur.

Commit proposé après vérification : `chore: initialize project structure`.

Fichiers du commit proposé : `.gitignore`, `.env.example`, `pyproject.toml`,
`requirements.txt`, `requirements-phase1.lock.txt`, `docker-compose.yml`,
`AGENTS.md`, `README.md`, les quatre documents `docs/`, les deux modules
`src/ecommerce_assistant/`, `scripts/check_environment.py`, `tests/test_config.py`
et `.github/workflows/tests.yml`. Aucun commit n'a été créé automatiquement.

## Phase 2 — Couche structurée réalisée

L'utilisateur a fourni les neuf CSV sous `data/raw/olist/`, puis autorisé la phase 2.
Les règles `AGENTS.md` reflètent maintenant cette autorisation. La phase 3 attendra
sa validation.

Fonctionnalités : manifeste de schéma, validation stricte des CSV et valeurs typées,
import SQLite par lots, PK/FK imposées, index de jointure, conservation des montants
source et ajout de centavos entiers, gestion explicite des NULL, conservation des
doublons, empreintes SHA-256, contrôles d'intégrité et diagnostics de qualité.
Les sorties existantes sont protégées contre l'écrasement.

Sorties locales exclues de Git :
- `data/processed/olist/olist.sqlite3` : neuf tables, 170 721 280 octets.
- `data/processed/olist/quality_report.json` : types, lignes, vides, doublons et hashes.
- `data/processed/olist/analytics_validation.json` : six requêtes, références et comparaison.

Vérifications sur les données réelles : import réussi ; `integrity_check=ok` ; aucune
violation FK. Les six groupes d'analyses concordent avec les calculs indépendants
sur CSV. Les hashes des CSV ont été revérifiés avant et après ces calculs et la base
est restée inchangée pendant la validation. Le détail des anomalies conservées et
des résultats mesurés est dans [DATA_QUALITY.md](DATA_QUALITY.md).

Fichiers du jalon : nouveaux modules `src/ecommerce_assistant/data/`, scripts
`prepare_olist.py` et `validate_olist_analytics.py`, tests `test_olist_data.py`,
documents `DATA_SCHEMA.md` et `DATA_QUALITY.md`. Mises à jour : `.env.example`,
`config.py` (chemin SQLite), `AGENTS.md`, `README.md`, architecture, décisions, plan
et ce suivi. Aucun ajout de dépendance.

Suite complète finale : **26 tests réussis en 2,53 s**. Les nouveaux tests couvrent
le respect des données brutes, les CSV multilignes et mal formés, les valeurs typées
invalides, les PK/FK, les catégories non traduites, les doublons légitimes, le refus
d'écrasement, les calculs connus sans multiplication par jointure et l'application
réelle de la lecture seule. `pip check` ne détecte aucune incompatibilité et le
script de configuration renvoie `ok`. Le contrôle final `ruff check .` passe après
correction d'un défaut de longueur de ligne. Git confirme que les CSV, la base et
les rapports locaux sont ignorés et qu'aucun fichier du dossier `data/` n'est suivi.

Limites actuelles : pas d'assistant, de RAG, de serveur MCP ni de SQL libre exposé.
Les six requêtes fixes sont en lecture seule ; la validation des requêtes générées,
les restrictions de schéma et les limites d'exécution restent à développer en phase 5.
Le moteur Docker n'a pas été revérifié pendant cette phase, qui n'en dépend pas.

Commit proposé pour la phase 2 : `feat: implement olist data ingestion`.
Le dépôt n'a toujours aucun commit ; créer d'abord le checkpoint de phase 1 en
sélectionnant ses fichiers, puis ce jalon, avec séparation des modifications communes
si souhaité. Aucun commit ni push automatique.

Suite autorisée le 14 novembre 2026 : politiques synthétiques et baseline RAG (phase 3),
avec une explication et des sous-jalons pour comprendre chaque étape.

## Phase 3A — Sources et lecture Markdown vérifiées (14 novembre 2026)

Objectif : construire les preuves documentaires avant l'index ou le modèle.
Créés : huit politiques fictives DemoShop, 32 sections stables et un catalogue
Pydantic décrivant les identifiants, catégories, versions, langues et dates d'effet.
Les sources sont en anglais, les explications en français ; la qualité de recherche
en français n'est pas encore évaluée. Chaque texte signale son caractère synthétique
et sa séparation des transactions historiques Olist.

Le chargeur Markdown conserve le texte, l'empreinte SHA-256 des octets, les sections
et leurs lignes. Il normalise les fins de ligne en mémoire sans changer la source.
Il contrôle le catalogue, les chemins, titres, mentions synthétiques, sections,
doublons exacts et renvois internes/entre documents. Il ne construit pas d'index.

| Vérification exécutée | Résultat |
|---|---|
| `scripts/validate_policies.py --output data/processed/policies/source-validation-v1.json` | Statut ok ; 8 documents, 32 sections, références résolues |
| `pytest -q`, suite complète | 45 tests réussis en 2,93 s, dont 19 nouveaux tests de sources |
| `ruff check .` | Tous les contrôles passent |

Un test de fins de ligne Windows a initialement échoué parce que son fixture
rajoutait CR à des lignes déjà CRLF. La construction du fixture a été corrigée,
puis la suite complète a été relancée avec succès. Les contrôles techniques ne
constituent pas une preuve automatique de cohérence métier complète.

Fichiers ajoutés : `data/policies/manifest.json`, huit politiques `.md`,
`src/ecommerce_assistant/ingestion/`, `scripts/validate_policies.py`,
`tests/test_policy_corpus.py` et `docs/RAG_WALKTHROUGH.md`.
Fichiers mis à jour : `AGENTS.md`, `config.py`, `.env.example`, `README.md`,
`docs/PROJECT_PLAN.md`, `docs/ARCHITECTURE.md`, `docs/DECISIONS.md` et ce suivi.
Aucun ajout de dépendance, téléchargement de modèle ou appel API.

Inventaire local : `data/processed/policies/source-validation-v1.json`, exclu de Git.
Les sources synthétiques sont, elles, prévues pour Git. Aucun commit ni push effectué.
Commit proposé pour ce sous-jalon : `feat: add synthetic policy corpus and validation`.
Les checkpoints des phases précédentes restent à créer séparément ; les fichiers
communs devront être sélectionnés par changement pour conserver des jalons distincts.

Limites : lecture Markdown uniquement ; la version est déclarée sans registre
historique. Pas d'extraction PDF/TXT, de chunking, de embeddings, d'index Qdrant,
de génération citée ou de mesure retrieval à ce stade. L'état Docker n'a pas été
revérifié pour ce sous-jalon qui n'en dépend pas.

Prochaine étape : 3B, extraction PDF/TXT, découpage LangChain et métadonnées des
chunks, avec gestion persistante des doublons et versions. La phase 3 complète
reste en cours. La phase 4 attendra la validation utilisateur.

## Phase 3B — Extraction, chunks et registre vérifiés (14 novembre 2026)

Objectif : produire des passages recherchables sans perdre leur provenance et
gérer les mises à jour avant d'introduire les vecteurs.

Réalisé :
- Lecture MD/TXT UTF-8 et PDF textuels avec numéros de pages conservés.
- Refus explicite des PDF chiffrés ou entièrement sans texte ; aucun OCR.
- Découpage récursif LangChain par section Markdown ou page PDF, 1 000 caractères
  maximum et chevauchement cible de 150 caractères, séparateurs configurables.
- Métadonnées Pydantic : document, type, version, catégorie, langue, date d'effet,
  source, section/page, lignes, offsets, hash, UUID et date d'ingestion persistée.
- Registre SQLite distinct d'Olist, avec historique, chunks et pointeurs actifs.
- Ingestion transactionnelle du catalogue complet, détection de doublons exacts,
  réutilisation des passages inchangés, nouvelles versions et redécoupage technique.
- Désactivation des documents retirés du catalogue et conservation de l'historique.

| Vérification exécutée | Résultat observé |
|---|---|
| Installation `pip install -r requirements.txt` | Réussie ; extra documents installé |
| `ruff check .` final | Tous les contrôles passent |
| `pytest -q` final | **63 tests réussis en 3,32 s**, dont 18 cas ajoutés depuis 3A |
| `pip check` | Aucune incompatibilité détectée dans les dépendances installées |
| `scripts/check_environment.py` | Statut ok |
| Première ingestion réelle | 8 documents créés, **32 chunks actifs** |
| Deuxième ingestion réelle | 8 documents unchanged, toujours 32 chunks, aucun ID retiré |
| Hashes des 8 sources comparés au relevé 3A | Tous inchangés |
| `git check-ignore` du registre | Registre bien exclu de Git |

Les tests couvrent de vrais PDF miniatures générés localement, les pages vides et
les erreurs d'extraction, les offsets exacts, IDs stables et limites de taille,
la réutilisation du registre, les mises à jour/version bump, le refus de downgrade, le
redécoupage, le retrait du catalogue, les doublons historiques et le rollback d'un
lot après une erreur tardive. Un délimiteur de chaîne SQL et un défaut de style
relevés lors des premières vérifications ont été corrigés avant la suite finale.

Dépendances effectivement installées : langchain-text-splitters 1.1.3 et pypdf 6.21.4,
avec leurs dépendances transitives. Le relevé est `requirements-phase3b.lock.txt`.
L'ancien relevé phase 1 reste conservé. Aucun modèle d'embeddings ni LLM téléchargé,
aucun appel Groq et aucune indexation Qdrant.

Sortie réelle locale : `data/processed/policies/registry.sqlite3`. Le script affiche
un chunk réel avec ses métadonnées ; ses IDs et dates sont réutilisés au second run.
Les anciennes versions sont conservées pour l'audit ; `read_active_chunks` ne renvoie
que les passages actifs. Les IDs désactivés sont un delta local, pas une preuve de
suppression vectorielle ni un journal de synchronisation durable.

Fichiers ajoutés : `ingestion/extraction.py`, `chunking.py`, `registry.py`,
`scripts/ingest_policies.py`, `tests/conftest.py`, `tests/test_document_ingestion.py`,
`requirements-phase3b.lock.txt`. Mises à jour : chargeur des politiques, configuration
et `.env.example`, dépendances, tests existants, `AGENTS.md`, README et documents
d'architecture, plan, décisions, parcours RAG et suivi. Les huit politiques et Olist
n'ont pas été modifiés pendant ce sous-jalon.

Limites : OCR, extraction fiable de mises en page complexes, index vectoriel et
génération restent hors de ce jalon. Le moteur Docker n'est pas requis pour 3B
et n'a pas été revérifié. Les résultats ne mesurent pas la pertinence du retrieval.
Les tests CI distants ne sont pas encore exécutés.

Commit proposé : `feat: add document chunking and versioned ingestion`.
Aucun commit ni push effectué. Les checkpoints précédents restent à créer séparément.
Prochaine étape : **3C, embeddings Sentence Transformers et indexation dense Qdrant**,
avec réconciliation des IDs actifs pour retirer les vecteurs obsolètes et reprendre
après un échec. La phase 3 complète reste en cours.

## Checkpoint GitHub — 14 novembre 2026

Destination fournie et autorisée par l'utilisateur :
`https://github.com/jyheeed/E-commerce-AI-Assistant.git`, branche `main`.
La consultation du distant avant publication ne renvoie aucune branche existante.

Les cinq commits de ce checkpoint regroupent les fichiers par responsabilité :
1. `chore: initialize project structure` — configuration, packaging et tests de base.
2. `feat: implement olist data ingestion` — import, qualité et références SQL.
3. `feat: add synthetic policy corpus and validation` — sources et lecture documentaire.
4. `feat: add document chunking and versioned ingestion` — chunks et historique local.
5. `docs: document architecture and project progress` — architecture, démarche et suivi.

Contrôles avant publication : **63 tests réussis en 3,35 s**, Ruff valide et aucune
incompatibilité détectée par `pip check`. L'inspection des 47 fichiers candidats
n'a relevé aucun fichier supérieur à 5 Mio ni motif de clé privée ou jeton reconnu.
Ce contrôle par motifs ne constitue pas un détecteur universel de secrets ; les
fichiers de configuration et les exclusions ont aussi été examinés.

Les CSV Olist, bases SQLite, rapports générés, environnement virtuel et `.env`
sont exclus. Les seules données destinées au dépôt sont les politiques synthétiques.
La publication utilise le push normal ; aucune réécriture d'historique n'est prévue.
La prochaine étape fonctionnelle reste 3C : embeddings et Qdrant.
