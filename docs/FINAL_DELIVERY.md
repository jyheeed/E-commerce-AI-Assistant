# Bilan de livraison — 17 décembre 2026

L’application locale, les outils d’évaluation et les supports sont livrés. **La définition académique complète du projet n’est pas satisfaite à ce jour** : les annotations humaines, les benchmarks scientifiques et l’accord humain/juge restent à réaliser. Aucune métrique fictive ne remplace ces étapes.

## Matrice de preuves

| Fonctionnalité | Implémentation | Validation hors ligne | Validation réelle | Preuve | Blocage |
|---|---|---|---|---|---|
| Données et six analyses Olist | Oui | Tests import/analyses | Intégrité ok, 0 violation FK, six calculs CSV concordants, base inchangée | [Relevé](evidence/FINAL_VALIDATION.json) | CSV non distribués dans Git |
| Ingestion et versions | Oui | Registre séparé, révisions, citations | Huit documents, 32 passages actifs contrôlés | [RAG](RAG_WALKTHROUGH.md), relevé | Aucun pour le corpus actuel |
| Dense et BM25 | Oui | Snapshots, filtres, incohérences refusées | Encodeurs et recherches exécutés | Relevé, snapshots locaux | Qdrant Server non validé |
| Hybrid RRF | Oui | Fusion et corpus commun | Trois passages au probe MCP | Relevé, [guide](HYBRID_RETRIEVAL.md) | Gain de qualité non mesuré |
| CrossEncoder | Oui | Contrat épinglé, erreurs et provenance | Modèle exécuté et recherche rerankée | Relevé, cache de validation local | Baseline anglophone ; qualité non mesurée |
| Query rewriting | Oui, optionnel | Conservation question, nombres, fallback | Chaîne réelle appelée ; question inchangée | Diagnostics locaux et [rapport](FINAL_REPORT.md) | Aucun gain établi |
| Génération citée | Oui | Assemblage canonique et erreurs | Scénario documentaire Groq répondu avec citation | Relevé et diagnostics locaux | Qualité globale non évaluée |
| SQL sécurisé / Text-to-SQL | Oui | Cas valides, adversariaux, limites, réparation | SQL généré et exécuté sur Olist | [Sécurité](SQL_SECURITY.md), relevé | Sous-ensemble volontairement limité |
| MCP réel | Oui, SDK officiel stdio | Sous-processus réellement lancé dans les tests | Trois outils, neuf tables, 99 441 commandes ; quatre modes retrieval | [MCP](MCP_PROTOCOL.md), relevé | Aucun pour stdio local ; backend Server distinct |
| LangGraph | Oui | Quatre routes, sécurité, pannes | ANALYTICS et HYBRID finaux répondus | [Agent](LANGGRAPH_AGENT.md), relevé | Benchmark agent non exécuté |
| Interface Streamlit | Cinq pages | AppTest cinq pages et conversation | Serveur HTTP 200 | Tests et relevé | Vérification visuelle native bloquée |
| Retrieval benchmark | Runner et exports | Métriques, groupes, erreurs, gel test | Non exécuté scientifiquement | [Guide](REPRODUCTION.md) | 50/63/50 annotations en attente |
| Generation benchmark | Quatre systèmes et juge | Lexical distinct du factuel, métriques nulles si absentes | Non exécuté | Guide, scripts | Revue et nouveau budget API |
| SQL / agent benchmark | Runner et 20 cas candidats | Dénominateurs, confusion, abstention, sécurité | Non exécuté | Guide, scripts | Revue des cas et nouveau budget pour mode live |
| Accord humain / juge | Formulaire par affirmation et CLI | Refus des avis incomplets ; accord/kappa | Non mesuré | `scripts/evaluate_judge_agreement.py` | Avis humains réels absents |
| Rapport / présentation / démo | Oui | Liens et structure vérifiés ; JS valide | HTML généré, sans captures inventées | Liens ci-dessous | Relecture visuelle sur poste de soutenance |

Les tests utilisent des fixtures, Qdrant mémoire et des API factices lorsque nécessaire ; ils ne sont pas une mesure de qualité métier. Les preuves de données, modèles, MCP et Groq réels sont distinctes. Le relevé exporté est une preuve de démonstration, pas un export de benchmark réutilisable dans le dashboard.

## Contrôles et résultats

Dernière suite complète : **378 tests réussis en 45,88 s**. Ruff, `pip check` et `git diff --check` passent. Le contrôle d’environnement valide Python 3.12.10 et SQLite 3.49.1. La présentation contient 14 diapositives ; sa navigation JavaScript passe `node --check`.

Les métriques scientifiques retrieval/génération/agent sont **Non évaluées**. On ne peut pas désigner la meilleure méthode, quantifier l’apport du BM25/RRF/CrossEncoder/rewriting, ni conclure au compromis qualité/latence. Les latences de scénarios ponctuels sont enregistrées mais ne constituent pas une distribution expérimentale.

## Commandes de lancement

```powershell
& .\scripts\run_app.ps1
# Vérification MCP sans API, hors autre recherche concurrente :
& .\.venv\Scripts\python.exe scripts/verify_mcp.py --local-path data/processed/qdrant_demo --search
```

Application : http://127.0.0.1:8501. Laisser Groq décoché : le budget réel autorisé **20/20** est consommé. Les modes sans API utilisent de vrais outils MCP, SQLite et les modèles locaux, avec une synthèse documentaire extractive.

## Livrables

- [Rapport technique en 23 sections](FINAL_REPORT.md).
- [Guide de reproduction, revue et campagnes](REPRODUCTION.md).
- [Présentation HTML de 14 diapositives](presentation/index.html), [JSON éditable](presentation/slides.json), CSS et navigation, notes orateur et impression PDF depuis le navigateur.
- [Scénario de démonstration et solution de secours](DEMONSTRATION.md).
- [Preuves expurgées](evidence/FINAL_VALIDATION.json) et [versions installées](evidence/ENVIRONMENT.json).
- [Checkpoint des commits réels](GIT_CHECKPOINT.md).

Le moteur natif de création de présentations n’était pas disponible dans cette session ; le livrable fourni est un HTML autonome, pas un PPTX. Aucune capture d’écran ni inspection visuelle réussie n’est revendiquée.

## Interventions humaines et autorisations restantes

1. Jihed et Eya relisent indépendamment les 50 questions, 63 qrels et 50 réponses R09, puis appliquent uniquement les approbations réelles via les deux formulaires. Corriger les propositions et régénérer les fiches si nécessaire.
2. Faire la double revue des 20 cas agent ; consigner les reviewers et garder les splits. Le jeu total comporte 70 candidats, sans remplissage artificiel jusqu’à 100.
3. Autoriser un **nouveau budget API explicite** avant les benchmarks de génération, le rewriting et l’agent live. Les scripts locaux ne constituent pas une autorisation de dépense.
4. Exécuter développement, geler la configuration, puis test ; produire les exports et graphiques réels. Réviser le rapport et la présentation seulement depuis ces observations.
5. Annoter un échantillon d’affirmations du juge, calculer son accord avec les humains et analyser les désaccords.
6. Vérifier visuellement les cinq pages et les 14 diapositives sur le poste de soutenance ; valider les parcours et la lisibilité.
7. Pour valider Qdrant Server, rendre le moteur Docker disponible et relancer les checks serveur ; ne pas effacer les volumes ou l’historique des collections.
8. Relire les commits locaux. Un **push exige encore une autorisation explicite** ; aucun push n’est effectué.

Aucune permission supplémentaire n’est nécessaire pour consulter les livrables, utiliser le mode sans API ou effectuer la revue humaine. Les opérations indépendantes accessibles sont terminées ; les étapes restantes nécessitent les interventions ci-dessus.
