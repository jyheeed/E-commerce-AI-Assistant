# Phase 4 — Conception du retrieval avancé

## Ordre validé pour la conception

L'utilisateur a choisi le 19 novembre 2026 de conserver phase 4 = retrieval,
phase 5 = SQL/MCP/agent. Cette décision organise le plan ; **elle n'autorise pas
le démarrage de l'implémentation**. La présente mission clôture la phase 3 et
prépare les suivantes. Aucun module futur vide ni nouvelle dépendance installée.

La phase 4 de `PROJECT_PLAN.md` attend BM25, recherche hybride, CrossEncoder et
comparaison préliminaire. R11 porte ces fonctionnalités ; nous le décomposons en
R11a/4A, R11b/4B, R11c/4C et R11d/4D. R09 (annotations) et R10 (contrat d'inférence)
conservent leurs identifiants et servent de préparation, sans renommer R06–R08.

## Architecture cible et compatibilité

```mermaid
flowchart TD
    SRC[Catalogue actif] --> REG[(Registre existant)]
    REG --> SPEC[Contrat de snapshot complet]
    SPEC --> D[Dense Sentence Transformers]
    SPEC --> S[Sparse BM25 FastEmbed]
    D --> Q[(Snapshots Qdrant nommés)]
    S --> Q
    Q --> MODE[Dense / BM25 / hybride RRF]
    MODE --> RE[CrossEncoder facultatif]
    RE --> HITS[Hits avec IDs, scores et trace de méthode]
    HITS --> ANSWER[Contrat de preuves et assemblage canonique]
```

Conserver les chunks, UUID, versions, filtres documentaires et registre complet.
Conserver le dense comme baseline reproductible et les collections historiques.
FastEmbed produira les vecteurs `Qdrant/bm25` ; la révision/configuration réellement
disponible et ses bibliothèques seront fixées au jalon concerné, pas inventées ici.
Les téléchargements resteront explicites et interdits à l'import/tests offline.

Attention aux contrats réels : `PolicySearchResponse.method` vaut aujourd'hui
`dense`, `snapshot_fingerprint` inclut un owner dense-v1 et l'EmbeddingSpec dense,
et `_check_shape` accepte exclusivement le vecteur nommé dense. L'hybride n'est
donc pas interchangeable sans adaptation testée. Avant publication d'un index
sparse/hybride, définir un contrat partagé de snapshot/index dans le package,
compatible avec le dense actuel, incluant les spécifications dense et sparse
effectivement utilisées. Le reranker est une configuration d'exécution à tracer,
sans prétendre qu'il modifie les vecteurs stockés.

Cette extension devra préserver un seul validateur canonique, les snapshots
complets, les anciennes réponses/citations et les refus de mismatch. Ne pas
présenter un fingerprint dense comme preuve d'un index hybride. Utiliser un alias
distinct pour les nouveaux schémas, plutôt que modifier la collection dense active.

## Préparations R09 et R10

**Prochain sous-jalon exact recommandé : R10**, après autorisation de démarrage
de phase 4. Il prépare les contrats nécessaires à R11a ; ensuite préparer R09,
puis implémenter R11a/4A. Ce ne sont pas des conditions rétroactives de phase 3.

| Jalon | Objectif et fichiers futurs/concernés | Dépendances | Acceptation, tests et résultat démontrable | Risques |
|---|---|---|---|---|
| R09 préparation | Protocole et questions de développement, annotations source/section/chunk ; futur `evaluation/data/`, guide d'annotation | Corpus et UUID existants | Références vérifiées, origine humaine/automatique explicite, cas FR/EN et sans réponse ; validation des IDs/doublons ; documenter ce qui n'a pas été revu humainement | Faible couverture, fuite dev/test ; ne pas inventer des jugements humains |
| R10 préparation | Étendre le contrat d'inférence et futur contrat d'index partagé ; `embeddings/dense.py`, `retrieval/`, tests | Lecture des bibliothèques installées, schémas R11a | Versions Transformers/tokenizers et modèles/révisions enregistrées ; changement invalide le bon snapshot ; migration dense compatible testée, aucune suppression d'ancien index | Réindexation requise, empreintes mal comparées, compatibilité extras encore à prouver |

Le jeu de phase 6 reste à terme d'au moins 50 questions revues selon le plan
existant. La comparaison préliminaire peut utiliser un sous-ensemble de développement
explicitement limité ; ne pas annoncer que l'objectif scientifique final est rempli.

## R11a / 4A — BM25 versionné

- Objectif : recherche lexicale sur les mêmes chunks que le dense, avec filtres
  et références vérifiables. Résoudre progressivement l'extra sparse nécessaire.
- Fichiers prévus : service `embeddings/sparse.py`, `retrieval/sparse.py` ou
  service d'index partagé si cela évite la duplication, script lexical,
  configuration/pyproject et tests. Créer seulement les modules réellement utilisés.
- Dépendances : validation de phase 4, prérequis de contrat R10, protocole R09
  minimal et Qdrant compatible vérifié avant installation/téléchargement.
- Acceptation : chargement lazy, révision/configuration enregistrées, points issus
  du snapshot actif complet, construction vérifiée puis alias atomique distinct,
  retrait logique des sources obsolètes et conservation des collections d'audit.
- Tests : encodeur sparse factice offline, filtres, idempotence, reprise partielle,
  index obsolète, modèle changé, payload altéré ; intégration réelle séparée et
  explicitement déclenchée avec versions choisies.
- Risques : capacités BM25/IDF et API exactes du client/serveur à vérifier,
  mémoire de l'encodeur, décalage dense/sparse. Aucune compatibilité non testée annoncée.
- Démonstration : une question rend des passages/citations via BM25, avec méthode
  et snapshot exacts ; pas de génération LLM nécessaire.

## R11b / 4B — Recherche hybride

- Objectif : fusionner dense et sparse sur le même snapshot logique ; RRF est
  la proposition initiale à tester, pas une équivalence de scores.
- Fichiers : service `retrieval/hybrid.py`, contrat partagé, scripts et tests,
  configuration des candidats/fusion et docs.
- Dépendances : R11a, dense conservé, contrats R10 et filtres synchronisés.
- Acceptation : candidats des mêmes versions de sources, filtres avant fusion
  dans les deux branches, scores/méthodes/rangs interprétables, mode dense encore
  disponible ; génération via le même assemblage canonique adapté au contrat partagé.
- Tests : fusion sur exemples ordonnés connus, déduplication, égalités de score,
  une branche vide, filtres, mismatch et ancien snapshot refusé. Aucun API LLM dans tests.
- Risques : fusion de corpus incompatibles, classement arbitraire, ordre non stable,
  interprétation d'un score RRF comme probabilité.
- Démonstration : mêmes question/filtres en dense, BM25 et hybride, preuves conservées.

## R11c / 4C — Reranking

- Objectif : reclasser un ensemble borné de candidats hybrides via CrossEncoder.
- Fichiers : service `retrieval/reranking.py`, configuration/spec, tests et script
  comparatif. Utiliser la révision réellement vérifiée du modèle retenu.
- Dépendances : R11b, budget mémoire/CPU mesuré, téléchargement explicitement autorisé.
- Acceptation : entrée candidate bornée, aucune création de passage ou métadonnée,
  pin de modèle et limites tokens, chargement lazy/cache, scores et temps séparés.
- Tests : reranker déterministe factice, ordre, stabilité des UUID et citations,
  liste vide, textes trop longs, timeout/erreur, cache ; démonstration réelle séparée.
- Risques : troncature silencieuse, explosion de latence, confusion cosine/RRF/logits,
  amélioration supposée sans annotations.
- Démonstration : ordre avant/après et références identiques, sans score de qualité inventé.

## R11d / 4D — Comparaison préliminaire et revue

- Objectif : comparer dense, BM25, hybride et hybride+reranker sur le même jeu
  annoté de développement ; préparer les scripts réutilisables de phase 6.
- Fichiers futurs : runner `evaluation/`, validation des références, résultats
  locaux ignorés, tableaux/graphiques de mesures réellement exécutées et rapport.
- Dépendances : R09, R11a–c, décisions de k/candidats et séparation dev/test.
- Acceptation : version du corpus/snapshot/questions, seed, date, environnement,
  modèles et configs enregistrés, succès et erreurs conservés. Recall/Precision/Hit,
  MRR et nDCG sur exemples de métriques connus ; latences mesurées, chargement séparé.
- Tests : formules sur classements connus, cas sans pertinent, doublons, dénominateurs,
  références absentes ; aucun LLM juge ou coût API implicite.
- Risques : surapprentissage sur un corpus de 32 passages, corpus FR/EN asymétrique,
  sélection de seuls exemples réussis, confusion smoke/benchmark final.
- Démonstration : comparaison exportable avec tailles d'échantillons et limites explicites.

## Sortie de phase et lien avec l'agent

Avant revue de sortie, disposer des modes testés, d'une comparaison préliminaire
réellement exécutée et d'un dense toujours reproductible. Ne pas remplacer les
preuves de phase 3 par des résultats de classement non annotés. Les modules MCP
et LangGraph restent en phase 5 : [AGENT_DESIGN.md](AGENT_DESIGN.md) détaille leur
conception et R06/R07/R08 sans commencer leur implémentation.
