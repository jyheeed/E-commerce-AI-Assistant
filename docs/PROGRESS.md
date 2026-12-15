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

## Phase 3C — Recherche dense réelle vérifiée (14 novembre 2026)

Objectif : transformer les passages en embeddings puis rechercher des preuves dans
Qdrant, sans encore générer une réponse. État initial : dépôt propre, main alignée
sur origin/main, Docker arrêté et bibliothèques d'inférence absentes.

Le moteur Docker Desktop a été démarré avec autorisation. L'image Qdrant 1.15.5 a
été téléchargée, son volume local créé et le service démarré sur localhost:6333.
Le contrôle `/healthz` renvoie `healthz check passed`. Le volume reste conservé.

Installations autorisées : Torch **2.15.0+cpu** depuis l'index officiel CPU, puis
Sentence Transformers **5.7.0** et qdrant-client **1.15.1** avec leurs dépendances.
Le modèle public all-MiniLM-L6-v2, révision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, a été téléchargé dans `.cache/models/`.
Les avertissements HF de limite anonyme et de symlinks Windows n'ont pas bloqué
l'opération. Aucun compte Hugging Face ni clé Groq n'a été nécessaire.

Fonctions implémentées : service d'embeddings lazy CPU, cache explicite, validation
des dimensions et tokens ; snapshots Qdrant vérifiés et publiés par alias atomique ;
reprise d'une collection partielle non publiée ; réutilisation d'un index inchangé ;
contrôle de fraîcheur avant/après recherche ; filtres catégorie/document/version ;
preuves textuelles, scores cosinus et citations avec provenance complète.
Les anciennes collections sont retenues pour audit et ne sont pas recherchées via
l'alias actif. Il n'y a pas de nettoyage destructif automatique.

| Vérification exécutée | Résultat observé |
|---|---|
| `docker compose up -d qdrant` et contrôle de santé | Serveur 1.15.5 opérationnel |
| `index_policies.py --download-model` | **32 passages encodés, 384 dimensions**, alias publié |
| Deuxième `index_policies.py`, modèle sans téléchargement | **0 passage réencodé**, alias inchangé |
| `verify_dense_retrieval.py --output data/processed/policies/dense-smoke-v1.json` | Les 3 sections attendues sont dans le top 3 |
| `search_policies.py` avec la question sur l'initiation, filtre refunds et k=1 | REF-03 retrouvée avec texte, métadonnées et citation |
| `ruff check .` | Tous les contrôles passent |
| `pytest -q` | **86 tests réussis en 5,84 s**, dont 23 cas ajoutés depuis 3B |
| `pip check` | Aucune incompatibilité détectée |

Les tests utilisent de vrais Qdrant en mémoire et des embeddings déterministes
factices. Ils vérifient les filtres, citations, index obsolètes, mises à jour,
payloads altérés, alias étrangers, échecs d'encodage, reprises partielles et changements
du registre pendant l'indexation ou la recherche. Les tests de l'encodeur vérifient
le chargement lazy, l'usage du cache, la dimension et le refus de troncature, sans
Torch ni téléchargement requis dans le job CI standard.

L'exécution réelle séparée utilise le modèle téléchargé et le conteneur Docker.
Résultats ordonnés des trois exemples : RET-01/SUP-01/RET-03 ; CAN-02/REF-03/RET-01 ;
SHP-03/REF-02/DEL-03. La section REF-03 est deuxième pour le remboursement : ce
résultat est conservé sans modifier le classement. Aucun Recall/MRR de benchmark
ou résultat de génération n'est déduit de ces trois exemples choisis à la main.

Sorties locales exclues de Git : poids dans `.cache/models/`, volume Docker et
`data/processed/policies/dense-smoke-v1.json` (questions, résultats, scores, citations,
configuration et durées). Relevé d'environnement versionnable :
`requirements-phase3c.lock.txt`, spécifique Windows/Python 3.12.

Fichiers ajoutés : modules `embeddings/` et `retrieval/`, scripts `index_policies.py`,
`search_policies.py`, `verify_dense_retrieval.py`, tests `test_dense_embeddings.py`
et `test_dense_retrieval.py`, guide `docs/DENSE_RETRIEVAL.md` et lock 3C.
Mises à jour : configuration et `.env.example`, dépendances, tests de configuration,
`AGENTS.md`, README et les documents de plan, architecture, décisions, parcours et suivi.
Les sources Olist et politiques n'ont pas été modifiées pour cette étape.

Limites : qualité française non évaluée ; pas de génération Groq, agent ou MCP ;
pas de BM25/hybride/reranking ; benchmark complet encore à construire. Les anciens
snapshots consomment de l'espace ; la synchronisation locale s'exécute avec un seul
indexeur à la fois. La CI distante n'a pas été relancée pour ces modifications.

Commit proposé : `feat: add dense policy retrieval with Qdrant`.
Les changements de cette étape ne sont ni commités ni poussés automatiquement.
Prochaine étape : **3D, génération structurée et citée avec Groq via LangChain**.
La phase 3 reste en cours ; la phase 4 attendra la validation utilisateur.

## Audit de reprise et correction 3C — 19 novembre 2026

Mission : auditer l'existant et reprendre par un petit incrément vérifiable.
État initial confirmé : `main`, HEAD `81e2564`, cinq commits locaux, référence
locale `origin/main` identique ; 12 fichiers suivis modifiés et ajouts 3C non suivis.
Aucun fetch n'a confirmé le serveur distant. Les changements préexistants sont
conservés ; aucun commit ni push effectué.

Créés : [PROJECT_AUDIT.md](PROJECT_AUDIT.md), avec inventaire, matrice des
23 composants, anomalies, commandes et limites ; [ROADMAP.md](ROADMAP.md), avec
priorités, dépendances, acceptation, tests et complexités. README, plan, décisions
et guide dense mis à jour. Aucune migration d'architecture ni démarrage de phase 4.

Défaut reproduit : `DensePolicyIndex.search` pouvait renvoyer un passage valide
malgré un autre point absent, étranger ou altéré hors filtre. Quatre nouvelles
régressions ont échoué avant correction (**4 failed, 17 deselected, 5,67 s**).
La recherche vérifie maintenant tout le snapshot (IDs/payloads et schéma) avant
encodage et après requête. Les tests contrôlent aussi un dommage pendant la
requête. Aucun index réel n'a été modifié ; les cas utilisent Qdrant en mémoire.

| Vérification exécutée | Résultat observé |
|---|---|
| Suite initiale | 86 tests réussis en 8,95 s |
| Suite après correction | **90 tests réussis en 9,21 s** |
| Ruff et pip check avant/après | Passent ; aucune dépendance cassée installée |
| Script environnement | ok ; Python 3.12.10, SQLite 3.49.1 |
| Imports des 14 sous-modules | Réussis, sans importer Torch/Sentence Transformers |
| Catalogue et registre réels lus sans écriture | 8 documents, 32 sections, 32 chunks actifs |
| SQLite Olist réel | integrity_check=ok ; 0 violation FK |
| Six analyses SQL contre références CSV réelles | Toutes concordent |
| Hashes sources/import et avant/après calcul | Tous concordent ; brut et base inchangés |
| Compose config isolé hors sandbox | Code retour 0 |
| Docker version / compose ps hors sandbox | Échec : pipe moteur Docker Desktop Linux absent |
| GET Qdrant local /healthz, timeout 3 s | Inaccessible |
| git diff --check | Passe |

Les commandes Python ont nécessité l'autorisation d'accès WindowsApps. Docker
a également été vérifié hors sandbox pour écarter une simple restriction de profil.
Les versions installées sont enregistrées dans l'audit. La clé Groq est absente
dans la configuration effective ; aucune valeur de secret affichée ou modifiée.

Limites : contrôle complet des payloads O(N) deux fois par recherche, pas de
vérification des seules coordonnées des vecteurs ni d'isolation distribuée.
Serveur Qdrant réel, inférence réelle, extra IA complet, CI distante et assistant
de bout en bout restent UNVERIFIED cette session. Génération, MCP, agent, UI et
benchmarks restent absents. Aucun téléchargement ou appel LLM effectué.

Références GitHub demandées inspectées en lecture seule ; pas de code réutilisé,
pas de licence déduite de leur seule disponibilité publique. Détails dans l'audit.

Fichiers de correction : `src/ecommerce_assistant/retrieval/dense.py`,
`tests/test_dense_retrieval.py`. Fichiers de documentation : `docs/PROJECT_AUDIT.md`,
`docs/ROADMAP.md`, `README.md`, `docs/PROJECT_PLAN.md`, `docs/DECISIONS.md`,
`docs/DENSE_RETRIEVAL.md`, `docs/PROGRESS.md`.
Commit proposé après validation : `fix: reject inconsistent dense retrieval snapshots`.
Les deux fichiers de code concernés sont encore non suivis avec le reste du
jalon 3C : sélectionner également leurs dépendances pour un checkpoint cohérent.

Prochain objectif proposé : **3D, contrat de réponse structurée et citations
validées hors ligne, puis adaptateur LangChain/Groq et démonstration réelle**.
La phase 3 reste ouverte ; la phase 4 nécessite toujours la validation utilisateur.

## Jalon 3D — Réponses structurées et citations hors ligne (19 novembre 2026)

Périmètre explicitement demandé : contrat, validation, assemblage déterministe et
tests offline. AGENTS.md, audit, roadmap, modèles de chunks/retrieval et tests
existants inspectés avant modification. Les changements 3C et de l'audit présents
au départ sont conservés. Aucun commit, push ou opération Git destructive.

Créés : `src/ecommerce_assistant/rag/__init__.py`, `rag/models.py`, `rag/answers.py`,
`tests/test_rag_answers.py`, `docs/STRUCTURED_ANSWERS.md`.

Contrats : `AnswerDraft` non fiable, `CitationReference`, `ValidatedCitation` et
`StructuredAnswer`. États `answered`, `insufficient_context`, `error` cohérents,
avec abstention explicite et codes d'erreur bornés. L'assemblage compare résultat
retrieval et snapshot actif complet fourni par l'application, avec EmbeddingSpec
indépendant. Chaque hit doit correspondre au texte et aux métadonnées canoniques ;
chaque citation doit venir des hits de cette question et correspondre à document,
version, snapshot, page/section et extrait exact. Validation de tous les claims
avant déduplication, tri et numérotation ; références affichées produites par code.

| Vérification exécutée | Résultat observé |
|---|---|
| Première exécution du nouveau module | 39 passed, 1 failed in 4.82s ; round-trip JSON de référence calculée refusé comme champ supplémentaire |
| Diagnostic et correction | Référence dérivée et vérifiée à la construction/relecture ; tests de sortie sérialisée incohérente ajoutés |
| Module 3D final | **47 passed in 4.32s**, 0 échec |
| Suite complète | **137 passed in 8.96s**, 0 échec |
| Ruff final | Tous les contrôles passent après correction des longueurs de lignes |
| pip check | Aucune dépendance installée cassée |
| Script environnement | ok, Python 3.12.10, SQLite 3.49.1 ; aucun service externe testé |
| Imports et schémas JSON 3D | `AnswerDraft` et `StructuredAnswer` exportables ; ni Torch ni Sentence Transformers importés |
| git diff --check final | Code retour 0 |

La première tentative Python dans le sandbox est bloquée par WindowsApps ; les
vérifications ont été exécutées après autorisation hors sandbox. Les tests 3D
bloquent les connexions socket et l'encodage réel, et utilisent un registre
temporaire et des résultats de recherche déterministes. La fixture de page PDF
teste les métadonnées de citation ; l'extraction PDF reste couverte par les tests
d'ingestion existants. Aucun test unitaire ne démontre une génération réelle.

Aucune dépendance ajoutée, aucun appel Groq, téléchargement, modèle chargé ou
accès au serveur Qdrant ; aucune écriture dans les données/registre réels. Docker,
Qdrant réel et clé Groq n'ont pas été revérifiés dans ce jalon. Les blocages relevés
à l'audit restent historiques, sans nouveau diagnostic de disponibilité.

Limites : cohérence relative aux sources autorisées fournies par l'appelant,
sans relecture des fichiers, du registre ou de Qdrant par l'assembleur ; pas de
vérification sémantique, de seuil automatique de suffisance ou de traitement des
références libres dans le texte. Un test montre qu'une affirmation fausse peut
avoir une citation techniquement valide. Coût local linéaire dans la taille du
snapshot, plus tri et vérification des extraits ; aucun profil de latence mesuré.

Documentation actualisée : `README.md`, `docs/ARCHITECTURE.md`,
`docs/PROJECT_PLAN.md`, `docs/RAG_WALKTHROUGH.md`, `docs/ROADMAP.md`,
`docs/PROJECT_AUDIT.md` (note préservant son état historique),
`docs/DECISIONS.md` et ce suivi. Roadmap : R04a terminé ; R04b (adaptateur
LangChain/Groq) puis R05 (démonstration réelle) restent à réaliser.

Commit proposé après revue : `feat: add offline structured answers and citation validation`.
Liste : les cinq nouveaux fichiers ci-dessus et les huit documents actualisés.
Le checkpoint 3C est toujours non commité : ses dépendances devront être incluses
ou commitables séparément après validation. Aucun commit automatique.

Prochain objectif proposé : **intégration LangChain/Groq**, en conservant la
validation applicative indépendante du fournisseur. Aucun début de phase 4.

## R04b — Adaptateur LangChain/Groq (19 novembre 2026)

Mission utilisateur explicite : intégrer la génération documentaire sans MCP,
LangGraph complet, SQL dynamique, Streamlit, retrieval avancé ou benchmark.
AGENTS, audit, roadmap, contrats, progression et signatures réelles inspectés ;
état Git initial non propre, travaux 3C/R04a et audit conservés.

Implémentation : `rag/prompts.py` (prompt versionné et JSON des preuves),
`rag/groq.py` (adaptateur lazy et injectable, transport strict, conversion
`AnswerDraft`, usage et erreurs masquées), `rag/pipeline.py` (retrieval existant,
budget de contexte et assemblage canonique), script `verify_groq_generation.py`,
`tests/test_groq_generation.py`, guide `GROQ_GENERATION.md`.

Configuration ajoutée : tentatives max 1–3, délai de retry 0–5 s et budget
JSON+question en caractères. `StructuredAnswer.generation` facultatif, sans
modification des invariants R04a, contient uniquement diagnostics autorisés.
`pyproject.toml` déclare l'extra minimal generation ; `requirements.txt` l'installe
pour les tests offline, sans inférence locale ni modèle. `.env.example` complété,
aucun fichier `.env` secret modifié.

Sources Groq/LangChain officielles consultées pour modèle et mode strict ; défaut
GPT-OSS 20B conservé et configurable. Le code de langchain-groq installé révèle
un retrait silencieux du strict pour d'autres modèles ; garde explicite sur les
deux GPT-OSS compatibles et tests inspectant les requêtes 20B/120B. Aucun repli
automatique de modèle, de méthode ou de contrat. Détails/sources dans le guide.

| Vérification réellement exécutée | Résultat observé |
|---|---|
| Suite de référence avant installation | 137 passed in 11.85s |
| Résolution pip à blanc | Installation proposée : groq 1.7.0, langchain-groq 1.2.1, langchain-core 1.8.3 |
| Installation requirements | Réussie ; core 1.8.0 remplacé par 1.8.3 ; aucune bibliothèque d'inférence ajoutée |
| Premier module R04b | 42 passed in 11.36s ; quatre défauts de longueur Ruff ensuite corrigés |
| Module R04b final | **47 passed in 12.87s**, 0 échec |
| Suite complète finale | **184 passed in 18.76s**, 0 échec |
| Ruff final | Tous les contrôles passent |
| pip check final | Aucune dépendance installée cassée |
| Précontrôle du script réel, sans --run | **UNVERIFIED**, reason=groq_key_absent ; aucun appel de génération |
| Import du pipeline dans un processus neuf | Schéma TransportDraft disponible ; SDK Groq, Torch et Sentence Transformers non importés |
| Script environnement final | ok ; Python 3.12.10, SQLite 3.49.1 ; configuration locale uniquement |
| git diff --check final | Code retour 0 |

Le Python du sandbox est bloqué par WindowsApps. Tests/installation ont nécessité
les autorisations d'exécution hors sandbox. Les tests finaux utilisent la vraie
chaîne LangChain, le parseur strict et le SDK, avec httpx.MockTransport uniquement.
Les sockets et l'inférence réelle sont interdits dans les tests R04b. Qdrant en
mémoire utilise des vecteurs factices, sans mesure de pertinence sémantique.

Couverture : une/plusieurs citations, absence/insuffisance de preuves, références
fabriquées, IDs/pages/versions/snapshot, JSON vide/invalide, métadonnées absentes,
Pydantic, clé absente, auth/quota/timeout/connexion/5xx, retries bornés sans retries
SDK, usage même après parsing invalide, filtres et budget/ordre des passages,
références de passages écartés, documents malveillants réellement ingérés et
changement du registre pendant génération. Les sorties finales passent toujours
par `assemble_answer` ; une provenance du contexte incohérente lève explicitement.

La clé effective est absente au précontrôle. Le script est préparé avec --run
explicite et une tentative maximale, mais aucun appel Groq réel n'a été exécuté.
Docker, Qdrant externe et embeddings réels ne sont pas revalidés ici. La capacité
documentée du modèle ne garantit pas les droits d'un compte ou son accessibilité.
La CI distante et l'installation propre sur une autre machine restent UNVERIFIED.

Limites : validité technique distincte de faithfulness, prompt injection non
résolue sémantiquement, limites en caractères plutôt qu'en tokens, absence de
profil de performance, plusieurs parcours locaux du snapshot, pas de transaction
distribuée. L'usage est celui de la dernière réponse reçue, pas un total inventé
des tentatives dont l'usage manque. Timeout HTTP explicite sans deadline globale
stricte de toute la chaîne synchrone.

Documentation actualisée : README, architecture, plan, parcours RAG, contrats
structurés (note R04b), audit (note historique), roadmap, décisions et progression.
R04b terminé côté implémentation et tests offline ; R05 reste la validation réelle.

Commit proposé après revue : `feat: integrate LangChain Groq with validated RAG answers`.
Nouveaux fichiers : `src/ecommerce_assistant/rag/{groq,pipeline,prompts}.py`,
`scripts/verify_groq_generation.py`, `tests/test_groq_generation.py`,
`docs/GROQ_GENERATION.md`. Modifiés : `rag/models.py`, `config.py`,
`pyproject.toml`, `requirements.txt`, `.env.example`, `README.md`,
`docs/{ARCHITECTURE,PROJECT_PLAN,RAG_WALKTHROUGH,STRUCTURED_ANSWERS,PROJECT_AUDIT,
ROADMAP,DECISIONS,PROGRESS}.md`. Les dépendances 3C/R04a non suivies restent à
inclure dans un checkpoint cohérent après validation. Aucun commit ni push réalisé.

Prochain objectif recommandé : **R05, smoke Groq réel avec citations et
démonstration documentaire, puis clôture validée de la phase 3**.

## R05 — Infrastructure réelle vérifiée, génération BLOCKED (19 novembre 2026)

Mission : recontrôler la clé annoncée comme configurée et effectuer un unique
scénario réel sans retries, puis documenter les preuves. Consignes, documents,
script --help, configuration et adaptateur inspectés ; travaux non commités
préservés. Aucun secret affiché, copié ou modifié, aucun commit ni push.

Au contrôle effectif, Settings retourne **missing**. Diagnostic sans valeurs :
`.env` absent et variable du processus absente ; seule `.env.example` comporte
une valeur non vide. Le code charge correctement `.env`, pas le modèle versionné.
Aucune correction de configuration nécessaire ; l'utilisateur a été invité à
configurer le fichier local sans transmettre la clé. Il a indiqué qu'il le ferait
puis confirmerait. Le dernier contrôle de fichier constate toujours `.env` absent.

Docker initialement arrêté a été démarré après autorisation, puis le service
Qdrant existant via `docker compose up -d qdrant`. Volume et collections conservés,
aucune réingestion, indexation ou suppression. Docker 28.3.2, Qdrant 1.15.5,
health HTTP 200. Vérification complète du snapshot actif : 32 points = 32 chunks,
dense 384D Cosine, IDs/payloads/schéma conformes et hashes des sources concordants.
Recherche réelle avec MiniLM en cache, sans téléchargement : RET-01/RET-03/RET-02
sur la question du délai de retour, filtre returns et k=3.

Le point d'entrée existant `verify_groq_generation.py` a été exécuté avec --run
via un wrapper d'observation sur stdin : limite HTTP d'une requête Groq maximum
et observation du vrai assembleur. Le script s'est arrêté avant le pipeline :
`UNVERIFIED/groq_key_absent`, code retour 2, **0 requête HTTP Groq**, aucun
assemblage de réponse LLM à observer. Il ne s'agit pas d'un échec HTTP ou d'un
succès de génération. Aucun appel réel supplémentaire lancé.

| Vérification exécutée | Résultat observé |
|---|---|
| Python / dépendances | 3.12.10 ; core 1.8.3, langchain-groq 1.2.1, groq 1.7.0 ; qdrant-client 1.15.1 |
| Script --help | Option --run confirmée ; code inspecté : une tentative, retries SDK désactivés |
| Compose config isolé | Code retour 0 |
| Serveur Qdrant et recherche réelle | Health 200, 32 points, snapshot vérifié, modèle local réel |
| Tests ciblés dense/R04a/R04b | **115 passed in 46.41s**, 0 échec |
| Suite complète | **184 passed in 43.44s**, 0 échec ; référence conservée |
| Ruff / pip check | Passent |
| Script réel avec --run | Arrêt clé missing ; 0 appel Groq ; statut UNVERIFIED |
| git diff --check (sortie masquée pour éviter tout contenu de configuration) | Code retour 0 |
| git check-ignore | `.env` et les deux rapports locaux R05 sont ignorés |

Les tests utilisent Qdrant en mémoire et HTTP simulé ; l'infrastructure réelle
est vérifiée séparément. Les cas B–D (abstention, citation invalide et traçabilité)
sont couverts sans autre API par ces tests. Ils ne prouvent pas le jugement d'un
LLM réel sur les preuves insuffisantes. Aucun défaut de code reproduit dans R05,
donc aucune correction de production ni nouveau test reflétant seulement le code.

Preuves locales ignorées : `data/processed/policies/r05-infrastructure.json`
et `r05-groq-smoke.json`. Nouveau rapport : [R05_VALIDATION.md](R05_VALIDATION.md),
avec environnement, snapshot, question, résultats, limites et procédure de reprise.
Documentation actualisée : README, ROADMAP, PROJECT_PLAN, GROQ_GENERATION,
DECISIONS et ce suivi. Aucun fichier de configuration ou de production modifié.

Statut final de la tentative : **BLOCKED**, clé non chargée. Modèle configuré
`openai/gpt-oss-20b`, modèle effectivement appelé : aucun. Aucune réponse générée
ou citation de réponse ne peut être annoncée validée. R05 n'est pas PARTIAL,
car la génération réelle n'a pas réussi. R02 infrastructure est désormais réalisé.

Reprise : clé locale effectivement chargée (`configured`), puis scénario initial
avec un appel fournisseur maximum et vérification de la réponse/citations. La
phase 3 n'est pas clôturée ; la phase 4 reste soumise à validation utilisateur.
Qdrant reste démarré ; aucun volume ou collection supprimé.

Commit documentaire proposé après revue :
`docs: record R05 infrastructure validation and configuration blocker`.
Fichiers : `docs/R05_VALIDATION.md`, `README.md`, `docs/ROADMAP.md`,
`docs/PROJECT_PLAN.md`, `docs/GROQ_GENERATION.md`, `docs/DECISIONS.md`,
`docs/PROGRESS.md`. Aucun commit créé ; ne pas inclure les secrets ou résultats
locaux, ni intégrer implicitement les autres changements préexistants.

## R05.1 — Cause de provenance reproduite, correction et retest réel (19 novembre 2026)

Contexte utilisateur : premier appel personnel échoué sous GPT-OSS 20B, 1225 tokens
entrée/601 sortie, invalid_output/provenance. Son brouillon n'a pas été conservé,
ce que l'utilisateur a confirmé ; ces compteurs sont déclarés par l'utilisateur,
pas une preuve du contenu précis de ce brouillon. Aucun changement de prompt
supposé avant diagnostic. Fichiers et état Git inspectés, modifications préservées.

Défaut de diagnostic démontré : tous les contrôles de `assemble_answer` étaient
réduits par le pipeline à `provenance`. Ajout de codes bornés à l'exception et
d'un `diagnostic_code` facultatif de génération, activé seulement par
`rag_diagnostics_enabled`/`--diagnostics`, défaut false. Aucun prompt, brouillon
ou identifiant inconnu brut n'est journalisé. Les 9 nouveaux cas de diagnostic
passent ; suite intermédiaire : 193 tests réussis en 19,76 s.

L'utilisateur a ensuite explicitement autorisé **deux appels maximum** : un
diagnostic puis un retest après correction et validation offline. Exactement deux
requêtes HTTP Groq observées, une par exécution, avec garde bloquant tout second
appel dans chaque processus et retries SDK désactivés. Aucun troisième appel.

Le préflight réel a confirmé les trois UUID RET-01/RET-03/RET-02 identiques dans
les hits et dans le JSON de prompt, avec leurs textes inchangés ; 32 chunks actifs,
contexte + question 2102 caractères sur 12000 autorisés, aucune troncature.
Clé effective configured ; aucune valeur de secret affichée ou modifiée.

### Diagnostic réel, avant correction du transport

À 12:37:50 UTC, question originale inchangée, HTTP 200 et parsing AnswerDraft
réussi : seul `quote` échoue. ID, document, version, snapshot, page et section
correspondent à RET-01. L'extrait n'est pas une sous-chaîne exacte, mais le devient
après réduction des espaces/retours à la ligne : **excerpt_mismatch**. Ce n'est
donc pas une hallucination d'identifiant observée. Usage reçu : 1225/488 tokens,
une tentative, zéro citation finale. Cette preuve reproduit une cause exacte
de l'état signalé, sans prétendre reconstruire le brouillon antérieur perdu.

### Correction fondée sur cette preuve

Prompt v2 `documentary-fr-v2-passage-selection` et transport de citation limité à
`passage_id` (UUID canonique), sélection explicite du passage complet. Le résolveur
`citation_from_passage_id` ne cherche que dans les hits transmis et reprend leur
texte complet, espaces/retours à la ligne et métadonnées sans modification.
Le CitationReference applicatif complet passe toujours par `assemble_answer`
contre le registre indépendant. Pas de normalisation permissive, de remplacement
d'extrait libre, de suppression de citation, de changement de source/version ou
de désactivation de snapshot. Les vieux payloads avec quote sont rejetés par le
nouveau schéma extra=forbid. Les AnswerDraft injectés avec extraits faux restent rejetés.

Régression sur le vrai texte RET-01 : paragraphe reformaté refusé avec le même
code ; sélection par UUID conservant exactement la source et ses retours à la
ligne ; ancien payload portant un quote libre refusé. Autres cas : identifiant
inconnu, passage non récupéré, snapshot indépendant et abstention. Les tests HTTP
R04b sont adaptés au nouveau protocole sans retirer les tests de provenance
applicative (versions/pages/extraits invalides toujours couverts).

| Vérification finale | Résultat observé |
|---|---|
| Tests ciblés R04a/Groq | **108 passed in 57.79s**, zéro échec |
| Suite complète | **198 passed in 37.69s**, zéro échec |
| Ruff final | Passe après correction d'une ligne trop longue |
| pip check | Aucune dépendance installée cassée |
| Dépendances | Aucun ajout ou installation nécessaire |

### Retest réel après correction

À 13:00:01 UTC, même question, vrai Qdrant et cache MiniLM, modèle servi
`openai/gpt-oss-20b`, HTTP 200, une tentative. Usage reçu : **1191 tokens entrée,
420 sortie**. `StructuredAnswer.status=answered`, code retour du smoke 0,
texte indiquant **14 jours calendaires à compter de la livraison**. Une citation
RET-01, UUID `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`, `policy-returns` v1.0.0,
source `policies/returns.md`, lignes 6–12, page null. Le passage complet est cité
exactement, avec ses retours à la ligne, et tous les champs concordent au snapshot.
Les trois vrais assemblages (précontrôle/réponse/contrôle final) sont observés.

Preuves locales ignorées : `data/processed/policies/r05_1-diagnostic.json` et
`r05_1-retest.json`, sans prompt ou brouillon brut. La seconde contient la réponse
finale validée. Le rapport R05 conserve l'ancien blocage de clé comme historique
et décrit maintenant la cause, les deux appels et la réponse réelle inchangée.

Limites : une seule question réelle validée. La formulation « retour d'achèvement
de votre choix » est maladroite et le texte ne dit pas explicitement « fictif »
malgré le prompt ; synthetic=true demeure dans la provenance. Aucun appel
supplémentaire pour améliorer ce style. Pas de benchmark global de faithfulness
ou de robustesse ; granularité de citation désormais passage complet. L'impact
de coût/latence n'est pas déduit de ces deux observations.

Statut **R05 VALIDATED sur le scénario documentaire défini**, puis revue de
clôture de phase 3 à demander à l'utilisateur avant de commencer la phase 4.
Aucun MCP, LangGraph complet, SQL dynamique, Streamlit ou retrieval avancé ajouté.
Aucun secret, source brute, registre, index ou volume modifié pour la correction.
Aucun commit ni push effectué.

Fichiers R05.1 : `config.py`, `rag/models.py`, `rag/answers.py`, `rag/groq.py`,
`rag/prompts.py`, `rag/pipeline.py`, `scripts/verify_groq_generation.py`,
`tests/test_groq_generation.py` ; README et docs GROQ_GENERATION, R05_VALIDATION,
ROADMAP, PROJECT_PLAN, ARCHITECTURE, STRUCTURED_ANSWERS, RAG_WALKTHROUGH,
DECISIONS et PROGRESS. Les modifications 3C/R04a/R04b préexistantes sont conservées.

Commit proposé après revue : `fix: preserve canonical passage citations in Groq generation`.
Les modules antérieurs encore non suivis devront être checkpointés avec leurs
dépendances avant de sélectionner ce correctif isolément. Aucun commit automatique.

## Clôture phase 3 et conception des suites — 19 novembre 2026

Mission autorisée : revue de clôture, présentation, régressions offline, audit Git
et conception des phases suivantes. L'utilisateur a confirmé le maintien de
**phase 4 retrieval / phase 5 SQL-MCP-agent** ; cette réponse valide l'ordre du
plan, pas le démarrage de l'implémentation majeure. Aucun composant de phase 4/5
n'a été implémenté.

Critères de phase 3 relus dans PROJECT_PLAN : ingestion PDF/TXT/MD, métadonnées,
versions, dense et réponses citées. Ils sont satisfaits par le code/tests et les
preuves R05/R05.1 réinspectées. **Phase 3 clôturée sur ces critères convenus**,
sans ajouter après coup benchmark, agent ou UI comme obligations de clôture.
La conformité académique complète reste partielle ; sa matrice de 23 composants
est actualisée dans [PHASE3_CLOSURE.md](PHASE3_CLOSURE.md).

### Présentation et langue

Nouveau `rag/presentation.py` : vue immuable d'un StructuredAnswer déjà validé,
avis synthétique déterministe depuis les métadonnées citées, références canoniques
et statuts conservés. L'avis précède le corps via render_text ; aucun reparsing ou
réparation de référence. Les erreurs affichent un message localisé, le corps
réussi reste inchangé. Sans citation, pas de provenance de démonstration inventée.

Prompt v3 langue/concision : langue de la question ou consigne explicite,
préférence applicative auto/fr/en (`GROQ_RESPONSE_LANGUAGE`), réponse factuelle
courte et traduction française « retour pour changement d'avis ». Le script expose
--language fr|en et une sortie presentation à côté de answer. L'application doit
utiliser cette vue ou un indicateur équivalent, pas uniquement answer.text.

Le validateur canonique n'a pas été modifié : hash avant/après
EAB104E0F2B4CD9561988ED19D9ED3B6E413AFE7C83D15FFC239D45C2F68C2AD.
La réponse R05 enregistrée a été présentée hors ligne avec avis FR/EN et référence
RET-01 sans mutation de la réponse canonique. Cela ne traduit pas rétroactivement
son corps et ne revalide pas une génération réelle.

| Vérification exécutée | Résultat observé |
|---|---|
| Suite de référence | 198 passed in 36.44s |
| Présentation/Groq ciblés | 77 passed in 42.62s, zéro échec |
| Suite complète | **214 passed in 50.81s**, zéro échec |
| Nouveaux cas | 16 : FR/EN, langue du prompt, avis malgré omission/affirmation du modèle, citations/statuts inchangés et rejets conservés |
| Ruff final | Passe après six corrections de longueur de ligne |
| pip check | Aucune dépendance installée cassée |
| Aide du script | --language {fr,en} et garde --run confirmés sans appel fournisseur |
| git diff --check | Code retour 0, sortie capturée pour ne pas exposer de configuration sensible |

Python WindowsApps a nécessité les exécutions autorisées hors sandbox. Aucun
nouvel appel Groq, téléchargement, installation, écriture de données/index/registre
ou changement de volume. La qualité réelle du prompt v3 reste UNVERIFIED ; le
succès R05.1 concerne v2 et n'est pas réétiqueté comme test de v3.

### Git et protection des candidats publics

Inspection status/log/branches/remote/diff : main à 81e2564, référence locale
origin/main identique, cinq commits existants ; aucun fetch ou contrôle de CI
distante. À l'entrée : 12 fichiers suivis modifiés et ajouts 3C/R04a/R04b non
suivis ; stat initial 840 insertions/29 suppressions hors non suivis. Aucun stage.

Le scan des candidats a détecté une clé dans `.env.example`. Remise à vide du seul
champ GROQ_API_KEY de ce modèle public ; empreinte de `.env` local comparée en
mémoire avant/après, identique. Aucune valeur affichée, aucune clé remplacée ou
envoyée. Les cinq versions historiques locales du modèle ne contiennent pas la
clé courante/motif Groq recherché. Après retrait : **78 fichiers candidats examinés,
zéro correspondance, aucun fichier omis pour taille**. Ce scan n'est pas un
détecteur universel. Secrets, SQLite, brut, caches et preuves R05 sont ignorés.

Stratégie concrète dans [GIT_CHECKPOINT.md](GIT_CHECKPOINT.md) : dense cohérent,
génération/contrats/présentation cohérents, puis documentation de clôture/plans.
Les hunks partagés doivent être sélectionnés et testés avec leurs dépendances,
sans antidatage ni reconstitution fictive des essais passés. Aucun commit ou push.

### Livrables et suite

Créés : `src/ecommerce_assistant/rag/presentation.py`, `tests/test_rag_presentation.py`,
`docs/PHASE3_CLOSURE.md`, `docs/PHASE4_PLAN.md`, `docs/AGENT_DESIGN.md`,
`docs/GIT_CHECKPOINT.md`. Modifiés pour cette mission : config, prompt, constructeur
de chaîne Groq, script de vérification, tests Groq, modèle .env.example assaini,
README, AGENTS (description des extras) et documents d'architecture/plan/roadmap,
guides Groq/RAG/contrats, audit, R05, décisions et ce suivi. Travaux préexistants préservés.

La phase 4 est conçue : préparation R10 (versions d'inférence et snapshot partagé),
R09 (annotations), puis R11a/4A BM25, R11b/4B hybride, R11c/4C CrossEncoder et
R11d/4D comparaison préliminaire. Le contrat dense actuel ne peut pas être
assimilé sans adaptation testée à un snapshot hybride.
La phase 5 est conçue séparément : R06a/b SQL, R07a/b protocole MCP réel,
R08a/b/c graphe et synthèse avec preuves ; sécurité, budgets et tests sont détaillés.
Pas d'arborescence vide créée, pas de dépendance future installée.

Prochain sous-jalon recommandé : **R10**, après validation explicite de démarrage
de phase 4. Limites conservées : un seul scénario de génération réelle validé,
qualité FR/EN/faithfulness non mesurée globalement, indexeur unique, parcours
complets du snapshot, pile IA complète et reproduction distante non vérifiées.
