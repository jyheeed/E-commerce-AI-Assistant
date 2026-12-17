> **État courant — 17 décembre 2026 :** la mission finale a autorisé et livré SQL sécurisé, MCP stdio réel, LangGraph et Streamlit. 378 tests passent ; les modèles et le backend Qdrant local persistant sont vérifiés en réel, Qdrant Server ne l’est pas. Les benchmarks restent ouverts faute de revue humaine et de nouveau budget API (20/20 consommés). Voir [le bilan de livraison](FINAL_DELIVERY.md) et [le guide](REPRODUCTION.md). Le texte antérieur ci-dessous constitue l’historique des décisions et du plan.

# Roadmap de reprise — état après R11d

Cette roadmap complète [PROJECT_PLAN.md](PROJECT_PLAN.md), sans renuméroter ses
phases. Les constats et preuves à jour sont dans [PROJECT_AUDIT.md](PROJECT_AUDIT.md).
L'audit phase 0 est actualisé. R10, R11a et R11b sont implémentés hors ligne ;
leurs intégrations Qdrant réelles restent UNVERIFIED. R09 est en attente de revue
humaine. R11c/R11d sont réalisés hors ligne ; la phase 4 est clôturée techniquement.
Les performances scientifiques restent UNVERIFIED. R06 reste à autoriser.
Les priorités ci-dessous ordonnent les besoins, sans autoriser ces phases.

État de référence au 15 décembre : 231 tests, Ruff et `pip check` passaient ; la
configuration Compose est valide et les six analyses Olist concordent avec les
CSV. Au début de l'audit, `main` était propre et synchronisé avec `origin/main`
au commit `2658931`.
Les mises à jour documentaires de l'audit, le code/tests R10, les livrables R09
et l'implémentation R11a sont locaux et non commités.
Le moteur Docker est actuellement inaccessible ; la disponibilité Qdrant et la CI
GitHub distante restent non vérifiées. La preuve réelle R05.1 est datée du 19 novembre.

Complexité relative : S = modification localisée ; M = service et intégration
bornée ; L = plusieurs services, protocole ou campagne expérimentale. Ce ne sont
pas des estimations de temps mesurées. Les fichiers futurs ne seront créés qu'à
l'implémentation, sans arborescences vides.

## P0 — Fiabilité et blocages

| Tâche / état | Fichiers concernés | Dépendances | Acceptation et validation | Complexité |
|---|---|---|---|---|
| R01 — Refuser un index altéré hors des résultats ; réalisé | `retrieval/dense.py`, `test_dense_retrieval.py` | Code 3C existant | Suppression, ajout et altération hors filtre refusés avant encodage ; suppression pendant requête refusée ; 231 tests de la suite complète passent après R09 | S |
| R02 — Vérifier Qdrant réel ; validé historiquement en R05.1, indisponible au contrôle courant | `docker-compose.yml`, guide dense, rapport `R05_VALIDATION.md` | Docker Desktop et cache modèle | Preuve datée : Qdrant 1.15.5, 32/32 points, 384D Cosine et recherche réelle ; le 15 décembre, moteur/endpoint local indisponibles, aucune nouvelle validation | S |
| R03 — Publier le checkpoint phase 3 ; réalisé | Code, tests et documentation de phase 3 | Validation utilisateur de publication | Commit `2658931` poussé le 15 décembre ; `.env`, données brutes, bases et cache exclus ; worktree propre | S |

## P1 — Fonctions académiques manquantes

| Tâche / phase | Fichiers concernés | Dépendances | Acceptation et tests | Complexité |
|---|---|---|---|---|
| R04a — Contrat 3D et citations hors ligne ; réalisé | `rag/models.py`, `rag/answers.py`, `tests/test_rag_answers.py`, guide `STRUCTURED_ANSWERS.md` | Composants retrieval existants | 47 nouveaux tests passent, 137 au total ; références autorisées, provenance/snapshot/extraits contrôlés, doublons normalisés, abstention/erreur ; aucun appel externe ni nouvelle dépendance | M |
| R04b — Adaptateur LangChain/Groq ; implémenté | `rag/groq.py`, `rag/prompts.py`, `rag/pipeline.py`, modèles/configuration, extra generation, tests et script smoke | R04a ; preuve réelle distincte dans R05.1 | JSON Schema strict, assemblage obligatoire et garde d'erreurs testés hors ligne ; un scénario réel validé en R05.1 ; qualité générale et prompt v3 réel non mesurés | M |
| R05 — VALIDATED ; phase 3 clôturée | Script smoke, rapports R05 et PHASE3_CLOSURE, présentation FR/EN | Preuves réelles R05.1 et tests offline | Scénario réel de retour réussi ; 214 tests après clôture ; indication synthétique déterministe ; prompt v3 réel non retesté | M |
| R06 — Service SQL contraint, phase 5 à valider | Futur `data/sql.py`, schéma allowlist et tests adversariaux | Validation de phase ; schéma Olist réel | SELECT parsé, refus multi-instructions/écriture/ATTACH/PRAGMA utilisateur/objets hors schéma ; mode ro + authorizer ; plafond de lignes et interruption temps ; agrégats vérifiés sans multiplication des jointures | L |
| R07 — Serveur et vrai client MCP, phase 5 à valider | Futurs `mcp_server.py`, `mcp_client.py`, démo et tests protocole | R06, recherche testée, SDK officiel résolu | `initialize`, `list_tools`, appels réels de `run_sql`, `search_policies`, `explain_schema` ; erreurs validées ; stdio stdout sans logs ; processus arrêté proprement ; environnement enfant restreint | M |
| R08 — Routage et synthèse SQL/RAG/hybride, phase 5 à valider | Futurs `agents/`, modèles de réponse, tests de parcours | R04b, R07 | SQL, documentaire, mixte et hors périmètre ; outils réellement exécutés, traces, arguments validés, retries bornés ; séparation Olist historique/DemoShop démonstration | L |

Les jalons R06–R08 sont ici avant les optimisations dans l'ordre des besoins du
MVP. Le plan historique place retrieval en phase 4 et MCP en phase 5 : toute
inversion d'exécution sera proposée à validation, sans migration automatique.

## P2 — Évaluation, intégration et reproductibilité

| Tâche / phase | Fichiers concernés | Dépendances | Acceptation et tests | Complexité |
|---|---|---|---|---|
| R09 — Dataset candidat préparé, revue humaine en attente | `evaluation/data/`, `evaluation/review/R09_HUMAN_REVIEW.md`, guide et tests | Corpus DemoShop et registre actif ; autorisé | 50 questions, 63 qrels, 50 références proposées ; 32/32 passages couverts ; fiche lisible générée après validation structurelle ; statuts toujours `PENDING_HUMAN_REVIEW`. Aucun score ni baseline | M |
| R10 — Contrat d'inférence dense v2 ; implémenté hors ligne | `embeddings/dense.py`, `retrieval/dense.py`, tests dense et contrats RAG | Autorisation R10 accordée ; versions vérifiées dans le venv et le lock existant | Transformers/tokenizers entrent dans le fingerprint ; changement renouvelle le snapshot ; migration d'alias et conservation de l'ancien testées avec Qdrant mémoire. Migration sur serveur réel UNVERIFIED | M |
| R11a / 4A — BM25 versionné, implémenté hors ligne | `embeddings/sparse.py`, `retrieval/sparse.py`, scripts, tests et guide sparse | R11a autorisé hors ligne ; R09 en attente de revue ; Qdrant réel indisponible | FastEmbed 0.9.1, IDF, alias distinct, snapshots complets, vérification vecteurs/métadonnées, filtres et citations ; tests unitaires/mocks et Qdrant mémoire. Serveur réel UNVERIFIED ; aucun benchmark | M |
| R11b / 4B — Hybrid Retrieval, implémenté hors ligne | `retrieval/hybrid.py`, `retrieval/snapshot.py`, réponse RAG, scripts et tests | R11a, dense R10 et filtres | Dense/BM25/Hybrid; RRF à c=60 et top-k paramétrables; fingerprint corpus distinct des snapshots de branche; erreurs de mismatch explicites; traces scores/rangs; assemblage RAG canonique; Qdrant mémoire validé. Serveur réel UNVERIFIED | M |
| R11c / 4C — Reranking et rewriting, implémentés hors ligne | CrossEncoder, réécriture extractive et tests ; guide RERANKING_REWRITING.md | R11b, budget CPU/modèle autorisé | Candidats bornés, révision fixée, IDs/provenance inchangés ; pas de modèle dans tests offline | M |
| R11d / 4D — Comparaison préliminaire | Futur runner et rapport | R09, R11a–c | Quatre modes comparés avec mêmes annotations/configurations et latences réellement mesurées ; pas un benchmark final supposé | M |
| R12 — Benchmark retrieval scientifique, phase 6 à valider | Futurs `evaluation/`, jeu annoté, résultats locaux ignorés et graphiques | R09, R11 | Dense/BM25/hybride/hybride+reranker ; Recall@1/3/5/10, Precision@k, Hit@k, MRR, nDCG@k ; p50/p95 ; cas synthétiques de métriques connus, seed/date/versions/config/questions conservées ; chargement et requête distingués | L |
| R13 — Benchmark génération et agent, phase 6 à valider | Futurs runners génération/SQL/outils et guide d'annotation | R05, R08, R09, budget expérimental cadré | Sans RAG/RAG/agent/outils/hybride ; correctness, fidélité, validité/précision citations, sélection outils, SQL, refus, latence, tokens/coût si disponible ; revue humaine du sous-ensemble et accord avec juge | L |
| R14 — Test intégré du MVP et reproduction, phase 8 à valider | Tests intégration/E2E, workflow CI, guide d'installation | R08 et UI minimale R15 | Depuis une installation propre : question SQL, documentaire et mixte ; erreurs services ; aucun secret dans sortie ; CI offline distincte des jobs modèle/API | L |

R09 ne produit aucun score avant exécution. Les références et annotations sont
distinctes du corpus indexé et des exemples du prompt. Une expérience doit
enregistrer succès et échecs, pas seulement les bonnes réponses.

## P3 — Interface, qualité et documentation

| Tâche / phase | Fichiers concernés | Dépendances | Acceptation et tests | Complexité |
|---|---|---|---|---|
| R15 — Streamlit minimale puis enrichie, phase 7 à valider | Futur `app/` modulaire, extra UI, tests UI | R08, contrats de réponse stables | Chat relié à MCP, historique, tables, preuves consultables, erreurs lisibles ; un parcours SQL/RAG/mixte validé ; enrichir ensuite documents et dashboard | M |
| R16 — Import utilisateur et gestion documentaire | Services d'ingestion existants, future UI et tests | R15 ; choix explicite du besoin Excel/générique | MD/TXT/PDF avec limites de taille/pages, prévisualisation, catalogue/version/réindexation cohérents ; Excel/CSV génériques seulement si retenus avec schéma validé | M |
| R17 — Diagnostics et maintenabilité | Scripts CLI, futurs serveur/client, docs et tests | Avant exposition UI/MCP | Exceptions masquées, diagnostics stderr, pas de configuration brute ; tests d'erreur sans valeurs sensibles | S |
| R18 — Présentation fidèle de l'état et licence | README, audit, plan, décisions, progression ; éventuelle LICENSE | Choix de licence par les auteurs ; jalons vérifiés | Guides exécutables, fonctionnalités prévues distinguées des réalisées, CI distante référencée si consultée, périmètres des données explicites | S |

## P4 — Livraison académique

| Tâche / phase | Fichiers concernés | Dépendances | Acceptation et validation | Complexité |
|---|---|---|---|---|
| R19 — Rapport, slides et scénario de démonstration, phase 9 à valider | Futurs rapport technique, présentation, script et checklist démo | Résultats R12/R13, MVP R14/R15 | Architecture réelle, protocole et limites, tableaux/graphiques issus de runs conservés, historique Git vérifiable ; démo chronométrée réellement répétée | M |

## Prochain jalon concret

R05.1 a validé le scénario de retour avec Qdrant, embeddings et Groq réels le
19 novembre 2026 ; cela ne signifie pas que les services sont disponibles à chaque
contrôle ultérieur. Le checkpoint phase 3 est publié. Les modifications de l'audit,
R10, R09, R11a et R11b restent locales et non commitées ; Docker/Qdrant local est
indisponible. R10 est accepté hors ligne ; son intégration réelle reste UNVERIFIED.
R09 fournit 50 questions candidates, 63 qrels et 50 réponses proposées, toujours
en attente de revue humaine ; les textes encodés sont signalés dans un relevé avant/après.
R11a fournit le code sparse et R11b la fusion hybride hors ligne, mais aucune
indexation ni recherche sur le serveur réel n'a été exécutée.
Les sous-jalons sont détaillés dans [PHASE4_PLAN.md](PHASE4_PLAN.md) ; les objectifs
SQL/MCP/LangGraph dans [AGENT_DESIGN.md](AGENT_DESIGN.md). Aucun démarrage implicite.
Prochaine étape retrieval : R11c — CrossEncoder Reranking, après validation séparée.

## État après R11c — 16 décembre 2026

R11c est implémenté et testé hors ligne : reranking CrossEncoder et réécriture
extractive optionnelle, sans réindexation ni second pipeline RAG. 326 tests passent.
Modèles réels/Groq rewriting/Qdrant serveur UNVERIFIED ; R09 reste en revue humaine.
R11d est la prochaine proposition. Voir [rapport R11c](RERANKING_REWRITING.md).

## État après R11d — 16 décembre 2026

Phase 4 clôturée techniquement hors ligne, 339 tests réussis ; aucun benchmark
réel ni graphique de performances fictif. Runner à cinq configurations et exports
finalisés. Validation scientifique en attente de revue R09, modèles et serveur.
Prochaine proposition : R06 — SQL sécurisé/Text-to-SQL, non commencé.
Voir [matrice de clôture](RETRIEVAL_BENCHMARK.md).
