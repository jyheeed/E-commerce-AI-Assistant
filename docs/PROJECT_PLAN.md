# Plan de réalisation

Reprise du 19 novembre 2026 : [audit vérifié](PROJECT_AUDIT.md) et
[roadmap priorisée avec critères d'acceptation](ROADMAP.md). Correction 3C de
cohérence d'index validée par 90 tests hors ligne ; moteur Docker actuellement
inaccessible pendant l'audit. Le contrat 3D hors ligne est désormais implémenté :
137 tests passaient à R04a, dont 47 cas de réponses/citations. R04b ajoute
l'adaptateur LangChain/Groq testé hors ligne et le script de smoke explicite.
R05.1 a validé le scénario de retour avec Groq et Qdrant réels après correction
du transport des citations : 198 tests réussis, retest answered et citation RET-01.
La phase 3 est clôturée sur ses critères convenus : voir
[PHASE3_CLOSURE.md](PHASE3_CLOSURE.md) et [R05_VALIDATION.md](R05_VALIDATION.md).
Les phases 4 et suivantes restent soumises à validation.

## Jalons et critères d'acceptation

| Phase | Entrées et notions | Livrable vérifiable | État |
|---|---|---|---|
| 0 Audit | Workspace, Git, Python, Docker, consignes et cours | Prérequis constatés et architecture documentée | Audit réalisé |
| 1 Initialisation | Venv existant, configuration, packaging | Installation minimale, tests hors ligne, Compose validé | Socle vérifié ; Docker/Qdrant réels vérifiés en R05 |
| 2 Données | CSV Olist obtenus par procédure documentée | Profil qualité, schéma, import SQLite et SQL de référence testés | Réalisé ; utilisateur a autorisé la suite |
| 3 RAG baseline | Politiques synthétiques, modèles et Qdrant | Ingestion PDF/TXT/MD, métadonnées, versions, dense et réponses citées | Clôturée ; R05.1 réel daté et 214 tests offline ; v3 de présentation non retestée en réel |
| 4 Retrieval | Baseline et jugements de pertinence | BM25, hybride, CrossEncoder et comparaison préliminaire | Conçue dans PHASE4_PLAN ; implémentation à autoriser |
| 5 MCP et agent | Services SQL et retrieval testés | Trois outils, client MCP réel, routage SQL/RAG/hybride | Conçue dans AGENT_DESIGN ; pas encore implémentée |
| 6 Benchmark | Au moins 50 questions revues et références | Métriques retrieval/génération, erreurs, configurations et plots | À faire |
| 7 Streamlit | Agent et expériences fonctionnels | Chat, sources, documents, analytics et dashboard | À faire |
| 8 Qualité | Application assemblée | Tests intégration, bout en bout et reproduction propre | À faire |
| 9 Livraison | Résultats mesurés et historique progressif | Rapport, cahier des charges, présentation et démonstration | À faire |

Le jeu d'évaluation se préparera dès les phases 2–3 pour éviter de concevoir
l'évaluation uniquement après le système. Le fine-tuning reste une extension
facultative, après toutes les exigences obligatoires et clarification enseignante.

## MVP

Une question analytique, une question de politique et une question mixte devront
être traitées de bout en bout depuis Streamlit par les vrais outils MCP, avec
SQL vérifiable et citations. Le système devra refuser une réponse sans preuve.
Ce MVP précède l'enrichissement de l'interface et les optimisations.

Lors de la clôture, l'utilisateur a confirmé le maintien de la numérotation :
phase 4 retrieval et phase 5 agent. Les objectifs SQL/MCP/LangGraph demandés ont
donc été conçus en phase 5, sans les déplacer ou les implémenter implicitement.

## Dépendances externes et ressources

- Phase 2 : accès aux fichiers Olist, sans modification silencieuse du brut.
- Phase 3 : moteur Docker opérationnel, téléchargements de modèles et clé Groq locale.
- Phase 4 : mémoire/disque CPU pour embeddings et reranker ; mesurer avant optimisation.
- Phase 5 : validation des capacités de tool calling et sorties structurées du modèle.
- Phase 6 : annotations revues par l'équipe et budget API explicite pour les expériences.

Après chaque jalon : vérifier, mettre à jour la documentation, proposer un commit
ciblé, puis attendre la validation utilisateur avant la phase majeure suivante.

La phase 3 avance par sous-jalons expliqués dans [RAG_WALKTHROUGH.md](RAG_WALKTHROUGH.md) :
3A sources ; 3B extraction, chunks et versions ; 3C embeddings et Qdrant ; 3D réponses
citées. La préparation des sources ne prouve pas un RAG fonctionnel.
