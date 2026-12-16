État ciblé après R11d (16 décembre 2026) : phase 4 clôturée techniquement hors
ligne, 339 tests réussis ; performances scientifiques UNVERIFIED. Aucun nouvel
audit complet. Voir [matrice et blocages](RETRIEVAL_BENCHMARK.md). Les mises à jour
antérieures ci-dessous restent historiques.

Mise à jour ciblée du 16 décembre 2026 : R10, R11a et R11b sont implémentés
hors ligne ; 301 tests passent. R09 reste en revue humaine. Serveur réel
UNVERIFIED. Les constats du 15 décembre ci-dessous sont historiques ; voir
[R11B_REPORT.md](R11B_REPORT.md) pour le bilan actuel.

# Audit de reprise — état vérifié le 15 décembre 2026

## Résultats courants — phase 0

Cette mise à jour exécute la demande de reprise de phase 0 uniquement. Les
observations détaillées du 19 novembre ci-dessous sont conservées comme historique,
pas comme état courant. À la fin de l'audit, la phase 4 n'avait pas commencé ;
après autorisation explicite, le seul sous-jalon R10 a été implémenté hors ligne.
BM25, hybride et les phases suivantes n'ont pas commencé.
Le dépôt de référence et les ressources pédagogiques externes cités dans le cahier
des charges n'ont pas été consultés pendant cet audit ; leur contenu et leur
accessibilité restent **UNVERIFIED**.

### Dépôt et environnement

- Au début de l'audit, `main` était propre et suivait `origin/main`. Le HEAD local
  et le distant ont été vérifiés identiques :
  `2658931579a5e91ef22de32c8d45302b8f1000d6`. Les mises à jour documentaires
  et le code/tests R10 sont postérieurs à ce contrôle et restent locaux.
- Six commits sont présents depuis l'initialisation ; le checkpoint phase 3 est
  publié dans le commit `2658931`.
- Python 3.12.10, SQLite 3.49.1 et Pydantic 2.14.3. `pip check` ne signale
  aucune dépendance cassée.
- La configuration locale est valide. Le statut de présence de la clé Groq a été
  contrôlé comme booléen uniquement ; sa valeur n'a jamais été affichée. Aucun
  appel Groq, téléchargement ou chargement de modèle n'a été exécuté pendant cet audit.
- Le cache configuré contient des poids du modèle dense, mais cela ne valide pas
  l'inférence actuelle ni la disponibilité de Qdrant.
- `docker compose config --quiet` réussit. Le moteur Docker Desktop est arrêté ou
  inaccessible (pipe `dockerDesktopLinuxEngine` absent) et `/healthz` local sur
  `127.0.0.1:6333` ne répond pas. L'intégration Qdrant courante est donc
  **UNVERIFIED** ; la preuve réelle datée du 19 novembre reste historique.
- Les extras `generation`, `retrieval` et `vector-tests` sont déclarés dans
  `pyproject.toml`. Dans le venv courant, LangChain/Groq, Qdrant et Sentence
  Transformers sont présents ; FastEmbed, MCP, sqlglot, Streamlit et LangGraph
  ne sont pas installés. Leur simple déclaration dans l'extra `ai` ne prouve pas
  leur compatibilité intégrée.

### État des données et preuves

- Les neuf CSV Olist sont présents. La base SQLite contient neuf tables,
  `integrity_check=ok`, zéro violation de clé étrangère.
- Les six analyses SQL fixes correspondent toutes aux calculs indépendants sur
  les CSV. Cette comparaison a été exécutée en lecture seule et n'a écrit aucun
  rapport ou résultat.
- Le registre documentaire reste distinct de la base Olist : huit documents
  actifs, 32 sections et 32 chunks actifs. Les versions des chunks actifs
  correspondent au manifeste courant.
- Les politiques DemoShop sont synthétiques ; elles ne décrivent pas les
  conditions historiques Olist.

### Inventaire fonctionnel

Le workspace contient un package Python installé sous `src/ecommerce_assistant/`,
des scripts CLI, des tests hors ligne et une CI GitHub Actions Windows/Linux
déclarée pour Python 3.12. Les modules couvrent la configuration, les neuf tables
Olist et six analyses fixes, l'ingestion MD/TXT/PDF, le registre versionné,
l'indexation/recherche dense Qdrant, les réponses documentaires structurées,
les citations canoniques et l'adaptateur LangChain/Groq.

| Exigence académique | Statut | Preuve actuelle et limite |
|---|---|---|
| Ingestion documentaire et métadonnées | VALIDATED | Corpus local de 8 documents, registre distinct, versions et 32 chunks actifs ; tests hors ligne |
| RAG avec recherche dense | PARTIAL | Service et tests présents ; scénario réel R05.1 documenté, mais Qdrant est indisponible lors du contrôle courant |
| Citations vérifiables et abstention | PARTIAL | Validation canonique et un scénario R05.1 réel ; abstention couverte hors ligne, fidélité générale non mesurée |
| LangChain | PARTIAL | Splitter et adaptateur testés ; un scénario réel R05.1, mais prompt v3 et intégration générale non revalidés |
| LangGraph | MISSING | Aucun graphe d'agent dans le code |
| Analytique SQL | PARTIAL | Six requêtes fixes vérifiées contre les CSV ; aucun SQL dynamique/Text-to-SQL |
| BM25, hybride, reranking, query rewriting | MISSING | Aucun service de production ni comparaison |
| Serveur/client MCP et tool calling | MISSING | Aucun protocole MCP intégré |
| Benchmarks retrieval, génération et agent | MISSING | Pas de jeu annoté versionné ni de campagne métrique |
| Interface Web/mobile | MISSING | Pas de Streamlit ni de frontend |
| Dépôt Git documenté et historique | PARTIAL | Historique réel de six commits et branche distante synchronisée ; statut CI distant non vérifié |
| Rapport et démonstration finale | PARTIAL | Documentation technique existante ; pas de rapport académique complet ni de démo de bout en bout |

### Vérifications exécutées le 15 décembre

| Contrôle | Résultat observé |
|---|---|
| `git status --short --branch`, `git log -10 --oneline`, `git ls-remote origin refs/heads/main` | Au début de l'audit, arbre propre ; HEAD local = `origin/main` = `2658931` |
| `.venv\Scripts\python.exe --version` | Python 3.12.10 |
| `.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| `.venv\Scripts\python.exe -m ruff check .` | All checks passed |
| `.venv\Scripts\python.exe -m pytest -q` | 214 passed in 18.60s |
| `scripts/check_environment.py` | `status=ok`, configuration locale seulement |
| `docker compose config --quiet` | Réussi |
| `docker version` / requête locale Qdrant | Moteur inaccessible ; Qdrant ne répond pas |
| SQLite Olist, lecture seule | Intégrité OK, 9 tables, 0 violation FK |
| Analyses de référence | 6/6 résultats SQL égaux aux calculs CSV |
| Registre documentaire | 8 documents actifs, 32 sections, 32 chunks ; versions alignées |
| Ignorés Git | `.env`, CSV bruts, bases SQLite et cache modèle exclus |

`check_environment.py` vérifie la configuration locale, pas les services externes.
Les 214 tests sont la suite actuelle du dépôt, hors ligne ; ils ne prouvent ni un
appel Groq ni un test MCP, Qdrant ou LangGraph réel. Le contrôle GitHub Actions
distant n'a pas été effectué. Aucun modèle n'a été téléchargé et aucun volume,
registre, base ou fichier `.env` n'a été modifié.

### R10 — état après autorisation (15 décembre 2026)

R10 ajoute `transformers_version` et `tokenizers_version` à `EmbeddingSpec`. Ces
valeurs rejoignent déjà l'empreinte `snapshot_fingerprint` par sérialisation du
contrat ; le propriétaire d'index est passé de `dense-v1` à `dense-v2`. Un changement
de version produit donc un nouveau snapshot au lieu de réutiliser l'ancien.
La synchronisation garde les anciennes collections et bascule l'alias vers le
nouveau snapshot ; aucune suppression n'est ajoutée. Pas de nouvelle dépendance :
`sentence-transformers` déclare Transformers et Tokenizers, et le lock 3C contient
les versions effectivement observées (`5.23.0` et `0.23.3`).

Tests ajoutés : propagation des versions dans le contrat, invalidation après
changement de chacune des versions Transformers et Tokenizers, conservation de
l'ancien snapshot et migration d'un alias `dense-v1`. La suite complète après R10
passe : **217 passed in 25.58s** ; Ruff et
`pip check` passent aussi. Ces tests emploient Qdrant en mémoire et des embeddings
factices. Le moteur Docker reste indisponible : la migration n'a pas été vérifiée
contre le serveur Qdrant réel. Aucun modèle n'a été chargé et aucun index réel n'a
été modifié. Statut R10 : **IMPLEMENTED**, validation réelle Qdrant **UNVERIFIED**.

Le contrat de snapshot reste dense à ce stade. Le type et les métadonnées sparse
ne sont pas inventés tant que l'API FastEmbed et sa version ne sont pas vérifiées ;
aucune fonctionnalité BM25/hybride n'est livrée par R10.

### Blocages et prochaine étape

Le blocage immédiat à la validation réelle du retrieval est le moteur Docker
inaccessible. Les composants académiques manquants sont BM25/hybride/reranking,
Text-to-SQL sécurisé, MCP, LangGraph, évaluation annotée, interface et démo finale.
FastEmbed et les dépendances MCP/SQL/UI ne sont pas installées ; aucune installation
n'a été tentée dans cet audit.

R09 a depuis été préparé conformément à l'autorisation du 15 décembre : 50 questions
candidates, 63 qrels et 50 réponses proposées, toutes en attente de revue humaine.
Le validateur confirme les références aux 32 passages actifs. Aucun score ni
baseline n'a été produit, car Docker/Qdrant reste inaccessible et les annotations
ne sont pas encore validées. Voir [PHASE4_PLAN.md](PHASE4_PLAN.md) et
[evaluation/README.md](../evaluation/README.md). R11a/4A reste hors du périmètre
autorisé.

---

## Rapport détaillé historique — 19 novembre 2026

Les éléments ci-dessous décrivent l'audit précédent, avant les changements publiés
dans `2658931`. Ils ne remplacent pas les résultats courants ci-dessus.

À la clôture du 19 novembre, la matrice académique, les preuves réelles et les
limites de phase 3 étaient consignées dans [PHASE3_CLOSURE.md](PHASE3_CLOSURE.md)
et [R05_VALIDATION.md](R05_VALIDATION.md).

Ce rapport conserve l'état et les résultats de l'audit avant le jalon 3D.
Depuis, la couche de représentation/validation hors ligne est implémentée ;
voir [STRUCTURED_ANSWERS.md](STRUCTURED_ANSWERS.md) et [PROGRESS.md](PROGRESS.md).
L'adaptateur R04b est ensuite implémenté et testé hors ligne : voir
[GROQ_GENERATION.md](GROQ_GENERATION.md). Ces jalons ne revalident pas les services
externes ; ce rapport conserve ses constats et mesures historiques.

### Synthèse et méthode

Audit local du 19 novembre 2026, fuseau Europe/Paris, sur `main`, HEAD
`81e2564`. Ce rapport décrit le workspace, qui comprend du code 3C non commité,
et non uniquement le contenu publié. Aucun commit, push ou changement de phase
majeure n'a été effectué. Les fichiers déjà modifiés ont été conservés.

Le projet possède une couche de données Olist et une chaîne documentaire jusqu'à
la recherche dense. Il ne constitue pas encore un assistant utilisable de bout
en bout : génération, client/serveur MCP, agent, interface et benchmarks sont absents.
Une anomalie de cohérence de recherche a été reproduite puis corrigée pendant
cet audit. La suite passe de 86 à 90 tests.

Inspection : fichiers de configuration, scripts, modules de production, tests,
documentation et workflow CI ; inventaire des données locales sans afficher leur
contenu individuel. `.venv`, `.git`, caches, CSV bruts et résultats générés ont été
exclus de l'examen du code. Les versions installées ont été lues via les métadonnées.
Les données réelles ont fait l'objet de contrôles en lecture seule.

Les preuves historiques du 14 novembre dans `PROGRESS.md` restent historiques.
En particulier, aucun serveur Qdrant ni modèle réel n'a été utilisé avec succès
pendant cette session. Aucun appel LLM, installation ou téléchargement de modèle.

### 1. Inventaire et architecture actuelle

```text
src/ecommerce_assistant/
  config.py                 Pydantic Settings ; aucun appel externe à l'import
  data/schema.py            9 tables Olist, types, PK/FK et index
  data/pipeline.py          CSV stricts -> SQLite ; contrôle des hashes et qualité
  data/analytics.py         6 analyses fixes en lecture seule + références CSV
  ingestion/policies.py     Catalogue Pydantic, provenance, validation des sources
  ingestion/extraction.py   MD/TXT UTF-8, PDF textuels avec pages ; sans OCR
  ingestion/chunking.py     RecursiveCharacterTextSplitter LangChain
  ingestion/registry.py     SQLite séparé : historique et snapshot documentaire actif
  embeddings/dense.py       Sentence Transformers lazy, révision fixée, limites tokens
  retrieval/dense.py        Snapshots Qdrant, alias, filtres et citations de passages
scripts/                    8 points d'entrée CLI (voir ci-dessous)
tests/                      6 modules de tests + conftest
data/policies/              Catalogue + 8 documents synthétiques versionnables
docs/                       Architecture, décisions, guides et mesures historiques
.github/workflows/tests.yml Tests hors ligne Windows/Linux, Python 3.12
```

Points d'entrée : `check_environment.py`, `prepare_olist.py`,
`validate_olist_analytics.py`, `validate_policies.py`, `ingest_policies.py`,
`index_policies.py`, `search_policies.py`, `verify_dense_retrieval.py`.
Il n'y a ni backend HTTP, ni frontend, ni notebook, ni commande MCP dans le
workspace inventorié. Node n'est donc pas une dépendance du logiciel actuel.

```mermaid
flowchart LR
    CSV[9 CSV Olist immuables] --> IMPORT[Validation et import]
    IMPORT --> OLIST[(SQLite Olist)]
    OLIST --> SQL[6 analyses SQL fixes]
    CSV --> REF[Calculs CSV indépendants]
    REF --> COMP[Comparaison SQL et CSV]
    SQL --> COMP
    DOC[Politiques synthétiques MD TXT PDF] --> LOAD[Validation et extraction]
    LOAD --> SPLIT[Chunks LangChain]
    SPLIT --> REG[(Registre SQLite distinct)]
    REG --> EMB[Embeddings Sentence Transformers]
    EMB --> Q[Snapshot Qdrant et alias]
    REG --> SEARCH[Recherche dense CLI]
    Q --> SEARCH
    SEARCH --> HITS[Passages et citations]
```

Données locales constatées : neuf CSV sous `data/raw/olist/`, base Olist de
170 721 280 octets, rapports qualité et validation SQL ; registre documentaire de
86 016 octets, anciens rapports de sources et de smoke test dense. Le corpus
actuel contient 8 documents, 32 sections et 32 chunks actifs. Les politiques
DemoShop sont synthétiques et ne sont pas des politiques officielles Olist.

La base Olist possède les tables `customers`, `sellers`, `category_translation`,
`products`, `orders`, `order_items`, `order_payments`, `order_reviews`, `geolocation`.
Les montants analytiques sont en centavos BRL entiers. Les analyses fixes couvrent
années, statuts, totaux des articles, paiements, catégories et livraison ; elles
ne fournissent pas encore une interface SQL en langage naturel.

### 2. Git et protection du travail existant

Commandes exécutées : `git status -sb`, `git status --short`,
`git log --oneline -15`, `git branch -avv`, `git remote -v`, `git diff --stat`,
`git ls-files`, `git check-ignore`, `git diff --check`.

- Branche `main`, HEAD et référence locale `origin/main` à `81e2564`.
  Aucun fetch n'a été exécuté : l'état actuel du serveur distant reste UNVERIFIED.
- Distant configuré : `https://github.com/jyheeed/E-commerce-AI-Assistant.git`.
- Cinq commits locaux : socle (`98d4a04`), Olist (`5439d82`), sources (`9d56f58`),
  ingestion (`873c2e5`), documentation (`81e2564`).
- État initial : 12 fichiers suivis modifiés ; nouveaux chemins 3C non suivis.
  `git diff --stat` initial : 186 insertions, 26 suppressions, hors fichiers non suivis.
- Modifications initiales : `.env.example`, `AGENTS.md`, README, architecture,
  décisions, progression, plan, parcours RAG, dépendances, configuration et ses tests.
- Nouveautés initiales : guide/lock 3C, trois scripts denses, modules embeddings et
  retrieval, deux modules de tests. Leur présence ne signifie pas leur publication.
- `.env`, CSV, bases, résultats et caches de modèles sont bien ignorés ; le
  catalogue et les politiques synthétiques sont suivis. `.env.example` est visible.
- Aucun fichier `.env` contenant des secrets n'a été modifié ni affiché.

Le README décrit correctement les fonctions encore absentes. Son affirmation de
recherche dense fonctionnelle correspond aux preuves historiques ; la disponibilité
du service aujourd'hui doit être lue avec les limites de cet audit.

### 3. Environnement constaté

| Élément | Observation du 19 novembre |
|---|---|
| Python du venv | 3.12.10 ; accès WindowsApps bloqué dans le sandbox, fonctionne après autorisation |
| SQLite | 3.49.1 |
| Pydantic / Settings / dotenv | 2.14.3 / 2.16.3 / 1.2.4 |
| LangChain core / text splitters | 1.8.0 / 1.1.3 |
| qdrant-client | 1.15.1 |
| Sentence Transformers / Torch | 5.7.0 / 2.15.0+cpu ; versions constatées, inférence non relancée |
| Transformers / tokenizers | 5.23.0 / 0.23.3 |
| pytest / Ruff | 8.4.2 / 0.17.5 |
| Node / npm | 22.16.0 / 10.9.2 ; aucun package.json local à construire |
| Docker CLI | 28.3.2 ; configuration Compose valide |
| Moteur Docker Desktop | Pipe `dockerDesktopLinuxEngine` absent, même hors sandbox |
| Qdrant HTTP local | `/healthz` inaccessible sur 127.0.0.1:6333, délai limité à 3 s |
| Clé Groq | Absente dans les Settings effectifs ; aucune valeur affichée |

`pyproject.toml` est la source de déclaration. Le socle, `dev`, `documents` et
`vector-tests` alimentent `requirements.txt`. L'inférence est dans `retrieval`.
L'extra `ai` est une cible non validée globalement. `pip check` n'évalue que les
distributions installées : il ne valide pas la résolution complète de cet extra.
Les relevés phase1/3B/3C sont spécifiques à leur environnement ; leur reproduction
sur une machine propre reste UNVERIFIED. Seul Qdrant est défini dans Compose ;
aucun conteneur applicatif ni démarrage complet de l'assistant n'existe.

Configuration attendue : paramètres Groq (clé, modèle, température, tokens,
timeout), Qdrant (URL, alias, timeout, image et port Compose), modèle dense
(nom, révision, dimension, tokens, device, batch, cache), modèles sparse/reranker
prévus, chemins SQLite/manifeste/registre, chunking, k, limites SQL et logs.
Les paramètres sparse, reranker et SQL libre ne prouvent pas une implémentation.

### 4. Matrice de conformité académique

FUNCTIONAL signifie testé dans le périmètre indiqué. PARTIAL distingue une
fonction limitée ou une intégration incomplète. BROKEN exige un échec reproduit.
MISSING désigne du code absent. UNVERIFIED désigne une exécution non confirmée.

| # | Composant | Statut | Fichiers et preuves | Limite et prochaine action |
|---|---|---|---|---|
| 01 | Ingestion CSV et Excel | PARTIAL | `data/pipeline.py`, `test_olist_data.py` ; suite et références réelles passent | CSV Olist à schéma fixe ; Excel et import générique absents |
| 02 | Ingestion PDF | FUNCTIONAL | `ingestion/extraction.py`, `test_document_ingestion.py` ; PDF miniatures réels testés | PDF textuels catalogués ; OCR et mises en page complexes non validés |
| 03 | Métadonnées et gestion documentaire | FUNCTIONAL | `policies.py`, `registry.py`, tests corpus/ingestion ; lecture des 32 chunks réels | Gestion locale par catalogue ; UI absente |
| 04 | Chunking | FUNCTIONAL | `chunking.py`, tests offsets, taille, IDs, redécoupage | Limite en caractères, puis refus de troncature par l'encodeur |
| 05 | Embeddings | PARTIAL | `embeddings/dense.py`, `test_dense_embeddings.py` ; lazy/cache/dimension/tokens testés avec mocks | Réelle inférence UNVERIFIED cette session ; preuve historique en 3C |
| 06 | Vector store | PARTIAL | `retrieval/dense.py`, tests Qdrant en mémoire | Serveur local inaccessible ; intégration Docker UNVERIFIED |
| 07 | Recherche dense | PARTIAL | `test_dense_retrieval.py` ; filtres, snapshots, citations et cohérence testés en mémoire | Encodeur déterministe factice ; qualité sémantique non mesurée ici |
| 08 | BM25 / hybride | MISSING | Paramètres présents dans `config.py`, aucun service | Phase 4 après validation |
| 09 | Reranking | MISSING | Nom de modèle configuré seulement | CrossEncoder et comparaison à construire en phase 4 |
| 10 | Citations documentaires | PARTIAL | `citation_for`, métadonnées, tests provenance/pages | Citations de passages fonctionnelles ; citations de réponses absentes |
| 11 | LLM et génération | MISSING | Configuration Groq et extra planifié seulement | 3D ; clé absente, pas de client de génération |
| 12 | LangGraph / LangChain | PARTIAL | Splitter LangChain réellement exécuté et testé | Aucun graphe ou chaîne de génération |
| 13 | Tool Calling | MISSING | Aucun outil agent exposé | Validation d'arguments et sélection à tester |
| 14 | Serveur et client MCP | MISSING | Aucun module MCP | SDK officiel, découverte et invocation stdio réelles requis |
| 15 | SQL / tabulaire | PARTIAL | `data/analytics.py` ; six groupes SQL concordent avec CSV réels | SQL fixes uniquement ; langage naturel absent |
| 16 | Sécurité des outils | PARTIAL | Lecture seule SQLite testée ; chemins documentaires et révisions contrôlés | Aucun outil exposé ; SELECT parsé, allowlist, authorizer et limites à construire avant SQL généré |
| 17 | Interface Web | MISSING | Aucun module Streamlit/frontend | Conserver la cible Streamlit |
| 18 | Communication frontend/backend | MISSING | Aucun point d'entrée UI/API | Prévoir appel des services via l'agent/MCP |
| 19 | Benchmark retrieval | MISSING | `verify_dense_retrieval.py` contient trois smoke examples seulement | Jeu annoté, métriques et protocole absents |
| 20 | Benchmark génération | MISSING | Aucun module d'évaluation | Attendre génération ; comparaison et revue humaine requises |
| 21 | Tests automatisés | FUNCTIONAL | Suite pytest : 90 cas passent, dont Qdrant en mémoire | Aucun test assistant complet ni CI distante confirmée |
| 22 | Docker / reproduction | PARTIAL | Compose valide ; échec moteur reproduit | Moteur local BROKEN/inaccessible aujourd'hui ; installation propre et app complète UNVERIFIED |
| 23 | GitHub / documentation | PARTIAL | Cinq commits locaux, docs, distant configuré, workflow inspecté | Référence origin locale seulement ; CI distante et publication 3C UNVERIFIED |

### 5. Vérifications exécutées et résultats

| Commande ou contrôle | Résultat réellement observé |
|---|---|
| Python, pip check, Ruff, pytest dans sandbox | Python WindowsApps inaccessible ; vérifications réexécutées avec autorisation |
| `python --version` via le venv | Python 3.12.10 |
| `python -m pip check`, avant/après correction | Aucune dépendance cassée détectée |
| `python -m ruff check .`, avant/après correction | Tous les contrôles passent |
| `python -m pytest -q`, avant modification | 86 passed in 8.95s |
| Régressions `-k damage`, avant correction | 4 failed, 17 deselected in 5.67s ; absence de refus reproduite |
| `python -m pytest -q`, après correction | 90 passed in 9.21s |
| `python scripts/check_environment.py` | status=ok ; contrôle local uniquement |
| Import des 14 sous-modules via importlib/pkgutil | Réussi ; ni Torch ni Sentence Transformers importés |
| Chargement du catalogue et lecture du registre actuels | 8 documents, 32 sections, 32 chunks actifs |
| SQLite réel `PRAGMA integrity_check` / `foreign_key_check` | ok / 0 violation |
| Six analyses SQL réelles contre `calculate_csv_reference` | Tous les groupes concordent |
| Hashes des 9 sources comparés au rapport d'import | Tous concordent ; sources inchangées après calculs |
| Hash de la base avant/après vérifications | Inchangé |
| `docker compose config --quiet`, hors sandbox | Code retour 0, vérifié isolément |
| `docker version`, `docker compose ps`, hors sandbox | Échec : pipe du moteur Docker Desktop absent |
| GET local `/healthz`, timeout 3 s | inaccessible ; aucun service Qdrant validé |
| `git diff --check` | Code retour 0 |

L'initialisation Docker dans le sandbox a aussi échoué sur l'accès à son profil
et la découverte du plugin Compose ; elle a été répétée hors sandbox pour séparer
restriction d'accès et moteur réellement absent. Une tentative de diagnostic
Python `-c` a échoué sur les guillemets PowerShell avant d'exécuter son code ; le
diagnostic a ensuite réussi via here-string sur stdin. Ces échecs de lancement
ne sont pas des résultats fonctionnels du projet.

Pas d'installation de dépendances, d'import Olist réécrivant la base, de
réingestion du registre actuel, de téléchargement, d'appel Groq, de test HTTP
applicatif, de test MCP ou de build frontend. Les composants correspondants
sont absents ou leur prérequis indisponible. Les tests pytest utilisent leurs
propres fichiers temporaires et un Qdrant en mémoire.

### 6. Anomalies et écarts classés

Aucun problème CRITICAL démontré dans le périmètre exécuté. Les lacunes futures
de sécurité ne sont pas présentées comme des vulnérabilités déjà exposées.

| ID | Sévérité / priorité | Localisation et cause | Impact | Correction ou suite |
|---|---|---|---|---|
| A01 | HIGH / P0, corrigé | `retrieval/dense.py: DensePolicyIndex.search` validait l'alias et les seuls résultats renvoyés | Passage manquant/étranger/altéré hors filtre non détecté ; réponses fondées sur un snapshot incomplet | Contrôler tous les IDs/payloads et le schéma avant/après recherche ; quatre régressions reproduites puis vertes |
| A02 | HIGH / P0, bloquant local | Infrastructure Docker Desktop ; pipe moteur absent, Compose valide | Pas de validation serveur Qdrant ni de recherche CLI réelle aujourd'hui | Démarrer Docker Desktop, puis service existant et contrôle de santé sans supprimer le volume |
| A03 | HIGH / P1 | Absence de modules génération/MCP/agent/UI et d'évaluation | Exigences académiques non satisfaites de bout en bout | Livrer 3D puis phases validées ; critères dans ROADMAP |
| A04 | HIGH / P1, prérequis futur | `data/analytics.py: run_reference_queries` n'offre que des requêtes fixes | Cette fonction ne convient pas à l'exécution de SQL généré | Nouveau service SELECT parsé, tables autorisées, mode ro, authorizer, limites lignes/temps ; aucun SQL libre avant cela |
| A05 | MEDIUM / P2 | `embeddings/dense.py: EmbeddingSpec` enregistre Sentence Transformers et Torch, pas Transformers/tokenizers | Un changement de ces dépendances ne change pas à lui seul l'empreinte ; compatibilité d'index moins précise que le lock | Étendre le contrat, tester l'invalidation et reconstruire sous nouvel alias sans supprimer l'ancien |
| A06 | MEDIUM / P2 | `retrieval/dense.py: _records`, synchronisation et recherche | Lecture complète O(N), désormais deux vérifications par recherche ; aucune transaction distribuée ni verrou multi-indexeurs | Acceptable pour 32 chunks ; mesurer et concevoir un mécanisme de vérification versionné avant montée en charge |
| A07 | MEDIUM / P2 | `pyproject.toml [ai]`, locks Windows, workflow tests | Installation complète et CI distante non confirmées ; pip check local insuffisant | Résoudre par extras au jalon utile et valider une installation propre Windows/Linux |
| A08 | MEDIUM / P2 | `scripts/verify_dense_retrieval.py: EXAMPLES` | Trois exemples anglais ne mesurent ni robustesse, ni qualité française, ni refus | Corpus annoté versionné, séparation développement/évaluation, métriques et latences |
| A09 | LOW / P3 | `scripts/index_policies.py`, `search_policies.py`, ingestion : exceptions CLI non normalisées | Tracebacks techniques au lieu d'erreurs utilisateur ; validations brutes peuvent afficher des valeurs de configuration | Messages masqués et diagnostics stderr avant intégration UI/MCP |
| A10 | LOW / P3 | Dépôt sans fichier LICENSE dans l'inventaire | Conditions de réutilisation du code non explicites | Choix de licence par les auteurs, sans en attribuer une automatiquement |

Les vecteurs eux-mêmes ne sont pas relus/recalculés par la correction A01 : elle
vérifie schéma, identifiants et payloads. Une modification des seules coordonnées
avec payload intact n'est pas détectée. Une écriture concurrente après le dernier
contrôle reste possible : les snapshots doivent rester réservés à l'indexeur local
unique. Aucun test ne démontre une isolation transactionnelle distribuée.

### 7. Architecture cible et ordre recommandé

Conserver le package, SQLite, Qdrant et Streamlit prévus. Aucun intérêt démontré
à migrer vers React/Next.js ou à ajouter FastAPI pour le MVP local.

Chaîne cible : Streamlit -> orchestration LangChain/Groq (graphe LangGraph si
gestion d'état nécessaire) -> véritable client MCP -> serveur SDK officiel stdio
-> `run_sql`, `search_policies`, `explain_schema` -> services existants/enrichis.
stdout du serveur sera réservé au protocole ; diagnostics stderr. Les secrets
restent dans l'adaptateur fournisseur, jamais dans les prompts ni outils.

Le routage devra choisir SQL, RAG, les deux, ou clarification/refus ; borner les
retries ; conserver requêtes, preuves, sources et erreurs. La génération 3D devra
recevoir des passages comme données non fiables, valider les références citées,
s'abstenir sans preuve et distinguer données historiques et scénario DemoShop.
Une citation valide ne démontre pas automatiquement la fidélité d'une affirmation.

Le retrieval conservera snapshots et versions : dense baseline, puis BM25
FastEmbed/Qdrant, fusion hybride et CrossEncoder après autorisation phase 4.
Le benchmark comparera ces méthodes avec mêmes questions et annotations ;
génération sans RAG, RAG et agent seront évalués séparément. Le MVP SQL/RAG/mixte
doit précéder les enrichissements d'interface. Voir [ROADMAP.md](ROADMAP.md).

### 8. Références externes consultées

Lecture via le connecteur GitHub, sans exécuter ni recopier leur code :

- [AI Data Analyst Agent](https://github.com/raboudiano/ai-data-analyst-agent) :
  arborescence, README et `backend/app/ingestion/service.py`. La structure confirme
  FastAPI/Next.js et un service d'ingestion tabulaire/PDF ; le README ne suffit
  pas à démontrer un agent terminé. Retenir la séparation des responsabilités.
- [Bac Copilot](https://github.com/kenza-berred/Bac-Copilot) : arborescence, README,
  `backend/app/retrieval/hybrid.py`, `evaluation/metrics.py`,
  `scripts/mcp_client_demo.py`. Ces fichiers montrent des modes de recherche,
  des métriques et un client stdio. Le README décrit Chroma pour le dense,
  pas Qdrant. Retenir la comparaison de variantes et la démonstration protocolaire.

Aucun fichier LICENSE repéré dans les deux arbres récursifs consultés ; aucune
autorisation de réutilisation n'est supposée. Leurs tests, scores et intégrations
restent UNVERIFIED par cet audit. Aucun score de référence n'est repris comme
résultat de notre projet.

### 9. Reproduire les vérifications

Depuis la racine PowerShell, avec le venv existant :

```powershell
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m pytest -q tests/test_dense_retrieval.py -k damage
& .\.venv\Scripts\python.exe scripts/check_environment.py
docker compose config --quiet
docker version
docker compose ps
git diff --check
```

La régression `-k damage` doit passer après correction ; ses quatre échecs sont
l'observation enregistrée avant correction, pas un résultat à attendre aujourd'hui.

Pour répéter la comparaison réelle sans réécrire le rapport déjà existant :

```powershell
@'
from pathlib import Path
from ecommerce_assistant.data.analytics import (
    run_reference_queries, calculate_csv_reference, compare_results,
)
print(compare_results(
    run_reference_queries(Path("data/processed/olist/olist.sqlite3")),
    calculate_csv_reference(Path("data/raw/olist")),
))
'@ | & .\.venv\Scripts\python.exe -
```

La commande ci-dessus reproduit la comparaison ; les contrôles supplémentaires
de cette session ont calculé les SHA-256 avant/après et comparé ceux des CSV au
`quality_report.json`, puis exécuté les deux PRAGMA en connexion `mode=ro`.
Les scripts d'import/validation protègent les rapports existants : ne pas les
relancer avec l'intention d'écraser les sorties. Pour une reconstruction future,
utiliser un nouveau dossier de run.

### 10. Fichiers du présent jalon

Correction : `src/ecommerce_assistant/retrieval/dense.py` et
`tests/test_dense_retrieval.py` (fichiers déjà présents mais non suivis au départ).
Documentation : ce rapport, `ROADMAP.md`, liens README, `PROGRESS.md`,
`PROJECT_PLAN.md`, `DECISIONS.md`, `DENSE_RETRIEVAL.md`.
Les autres changements 3C visibles dans Git précèdent cet audit.

Commit proposé après revue : `fix: reject inconsistent dense retrieval snapshots`.
Comme les modules denses ne sont pas encore suivis, intégrer d'abord le jalon 3C
existant ou regrouper explicitement 3C et sa correction après validation ; ne pas
créer un commit de tests sans ses dépendances. Aucun commit ni push automatique.
