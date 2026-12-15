# Roadmap de reprise — 19 novembre 2026

Cette roadmap complète [PROJECT_PLAN.md](PROJECT_PLAN.md), sans renuméroter ses
phases. Les constats et preuves sont dans [PROJECT_AUDIT.md](PROJECT_AUDIT.md).
Périmètre actuel : phases 0–3 ; phases 4 et suivantes à valider avant démarrage.
Les priorités ci-dessous ordonnent les besoins, sans autoriser ces phases.

Complexité relative : S = modification localisée ; M = service et intégration
bornée ; L = plusieurs services, protocole ou campagne expérimentale. Ce ne sont
pas des estimations de temps mesurées. Les fichiers futurs ne seront créés qu'à
l'implémentation, sans arborescences vides.

## P0 — Fiabilité et blocages

| Tâche / état | Fichiers concernés | Dépendances | Acceptation et validation | Complexité |
|---|---|---|---|---|
| R01 — Refuser un index altéré hors des résultats ; réalisé | `retrieval/dense.py`, `test_dense_retrieval.py` | Code 3C existant | Suppression, ajout et altération hors filtre refusés avant encodage ; suppression pendant requête refusée ; 90 tests passent | S |
| R02 — Rétablir la vérification Qdrant réelle ; réalisé en R05 | `docker-compose.yml`, guide dense, rapport `R05_VALIDATION.md`, preuve locale ignorée | Docker Desktop redémarré, cache du modèle existant | Qdrant 1.15.5, health 200, 32 points/32 chunks, 384D Cosine, snapshot et sources concordants ; recherche réelle RET-01/RET-03/RET-02, aucun volume supprimé | S |
| R03 — Préserver le checkpoint 3C et rendre l'audit reviewable ; préparé | Modules/scripts/tests/lock/docs 3C déjà présents ; fichiers du présent audit | Revue utilisateur et validation du contenu Git | Diff vérifié, secrets/données exclus ; liste de commit approuvée ; aucun commit/push implicite | S |

## P1 — Fonctions académiques manquantes

| Tâche / phase | Fichiers concernés | Dépendances | Acceptation et tests | Complexité |
|---|---|---|---|---|
| R04a — Contrat 3D et citations hors ligne ; réalisé | `rag/models.py`, `rag/answers.py`, `tests/test_rag_answers.py`, guide `STRUCTURED_ANSWERS.md` | Composants retrieval existants | 47 nouveaux tests passent, 137 au total ; références autorisées, provenance/snapshot/extraits contrôlés, doublons normalisés, abstention/erreur ; aucun appel externe ni nouvelle dépendance | M |
| R04b — Adaptateur LangChain/Groq ; réalisé hors ligne | `rag/groq.py`, `rag/prompts.py`, `rag/pipeline.py`, modèles/configuration, extra generation, tests et script smoke | R04a ; pour le réel : R02 et clé Groq locale | JSON Schema strict vérifié sur HTTP simulé, conversion `AnswerDraft`, assemblage obligatoire, erreurs/retries/contextes bornés ; validation réelle UNVERIFIED (clé absente) | M |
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
| R09 — Préparer les annotations dès la baseline ; préparation possible en phase 3 | Futur jeu versionné d'évaluation, schéma et protocole dans docs | Corpus et références stables | Au moins 50 questions revues à terme, provenance humaine/automatique explicite, IDs/pages/sections vérifiables, cas français et refus ; validation des doublons et références ; séparation dev/test | M |
| R10 — Prochain incrément de préparation phase 4 : contrats d'inférence/index | `embeddings/dense.py`, contrats retrieval et tests, extras/locks au jalon | Validation de démarrage de phase 4 ; code/spec denses existants | Versions Transformers/tokenizers enregistrées, extension de snapshot pour sparse/hybride conçue et testée, dense compatible ; reproduction propre reste un contrôle ultérieur explicite | M |
| R11a / 4A — BM25 versionné | Futurs sparse/index/scripts/tests | Phase 4 autorisée ; R09/R10 préparés | Snapshots complets, filtres et alias distinct, encodeur lazy et refus des mismatches | M |
| R11b / 4B — Hybride | Futur retriever hybride et contrat partagé | R11a et dense compatible | Fusion documentée sur mêmes sources/filtres, scores et rangs tracés ; assemblage canonique conservé | M |
| R11c / 4C — Reranking | Futur CrossEncoder et tests | R11b, budget CPU/modèle autorisé | Candidats bornés, révision fixée, IDs/provenance inchangés ; pas de modèle dans tests offline | M |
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

R05.1 a validé le scénario de retour avec Qdrant, embeddings et Groq réels. Le
retest après correction de la transcription des extraits est answered et cite
RET-01 exactement. Les deux appels autorisés ont été consommés, sans retry.
La mission de clôture a satisfait les critères existants et ajouté une présentation
FR/EN avec avis synthétique calculé depuis les métadonnées. Phase 3 clôturée,
214 tests réussis. L'utilisateur maintient phase 4 retrieval / phase 5 agent.
Prochain sous-jalon recommandé après autorisation de phase 4 : **R10**, contrats
d'inférence et de snapshot partagé, puis préparation R09 et R11a/4A BM25.
Les sous-jalons sont détaillés dans [PHASE4_PLAN.md](PHASE4_PLAN.md) ; les objectifs
SQL/MCP/LangGraph dans [AGENT_DESIGN.md](AGENT_DESIGN.md). Aucun démarrage implicite.
Qualité linguistique réelle du prompt v3 et faithfulness restent non mesurées.
