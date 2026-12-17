# Checkpoint de livraison locale — 17 décembre 2026

La mission finale autorise les commits locaux après vérification ; aucun push n’est effectué. Le travail historique publié est préservé. Le relevé ci-dessous correspond à des commits réellement créés, sans antidatage.

| Commit local | Périmètre | Fichiers principaux |
|---|---|---|
| `666daa9` | Consolidation honnête audit/R10/R09/R11a–d interdépendants | 65 fichiers de retrieval, évaluation, tests et documentation préexistants |
| `f422f19` | R06 SQL sécurisé et Text-to-SQL | `data/business.py`, `data/sql.py`, `data/text_to_sql.py`, `test_secure_sql.py`, `SQL_SECURITY.md`, extras pyproject communs |
| `90fdf94` | R07 protocole MCP réel | client/contrats/serveur MCP, services/config, préparation modèles/index, `verify_mcp.py`, tests et guide |
| `7b41fc7` | R08 LangGraph et scénarios à budget borné | `agents/`, réécriture, `verify_live_agent.py`, tests et guide |
| `d442c0c` | Cinq pages Streamlit et installation | `app.py`, `ui/`, scripts PowerShell, requirements-app, CI et AppTest |
| `f7bbaeb` | Évaluation et revue humaine | runners génération/agent/retrieval, métriques, formulaires vierges, 20 cas candidats, tests |
| Commit de documentation finale | Rapport, support et preuves | README, plans/décisions/progression, bilan, reproduction, démonstration, rapport 23 sections, deck HTML 14 slides, relevés et vérification de livraison |

Le hash du commit de documentation finale se consulte avec `git log -1 --oneline` après création ; il n’est pas auto-inséré dans son propre contenu. Pour les listes exactes : `git show --stat COMMIT` ou `git show --format= --name-only COMMIT`. L’installation des extras partagés SQL/agent/ui est déclarée dans le commit SQL ; les modules correspondants arrivent dans leurs commits suivants.

Validation du workspace intégré avant commits : **378 tests en 45,88 s**, Ruff, pip check et diff check passent. Les commits intermédiaires ne sont pas présentés comme ayant chacun exécuté toute la suite indépendamment. Les données réelles ont été contrôlées séparément ; les benchmarks scientifiques restent non exécutés.

Un scan des 172 fichiers candidats n’a pas détecté la clé Groq courante ni les motifs de clé privée contrôlés. Ce scan ne constitue pas une garantie universelle. `.env`, CSV bruts, SQLite, caches, collections locales et résultats locaux restent exclus. Aucun secret n’est ajouté ; les fiches humaines sont livrées avec décisions vides.

L’état courant prime sur les anciennes mentions « aucun commit », « R06 à autoriser » ou « modèles absents » dans les rapports historiques. Les dernières limites sont dans [FINAL_DELIVERY.md](FINAL_DELIVERY.md).

---

# Checkpoint Git phase 3 — publié le 15 décembre 2026

Le checkpoint proposé dans le rapport historique ci-dessous a été réalisé et
poussé en un commit cohérent : `2658931579a5e91ef22de32c8d45302b8f1000d6`
(`feat: add hybrid policy retrieval and grounded answers`). Le distant
`origin/main` a été interrogé après le push et pointe sur ce même commit ; le
workspace était propre à ce moment-là. `.env`, données brutes, bases SQLite et
cache modèle n'ont pas été inclus.

Les mises à jour documentaires de l'audit et le code/tests R10 du 15 décembre
sont postérieurs à ce commit et restent locaux jusqu'à leur validation et leur
publication.

## Constat historique vérifié le 19 novembre 2026

- Branche `main`, HEAD `81e2564`, référence locale `origin/main` identique.
  Aucun fetch pendant la mission : état actuel du serveur distant UNVERIFIED.
- Distant configuré `https://github.com/jyheeed/E-commerce-AI-Assistant.git`.
- Cinq commits existants : socle, import Olist, politiques, ingestion versionnée,
  documentation. Leur historique est conservé ; aucun rebase/reset/antidatage.
- Douze fichiers suivis déjà modifiés à l'entrée, et ajouts non suivis depuis 3C.
  `git diff --stat` initial indique 840 insertions/29 suppressions, hors non suivis.
- Aucun fichier indexé au premier audit. Aucun stage, commit ou push effectué ici.

Le diff inspecté inclut code/configuration/dépendances/instructions, avec exclusion
des fichiers de secrets. Le contenu du modèle n'a été affiché qu'après retrait
de sa copie de clé. Le scan signalait `.env.example` ; ce champ est désormais vide,
le fichier `.env` local est resté identique. Les cinq versions historiques locales
du modèle ne contiennent pas la clé courante ni le motif Groq recherché.

`.env`, données brutes, SQLite, caches et résultats R05 sont ignorés. Les seuls
documents sous data destinés au dépôt sont les politiques synthétiques déjà prévues.
Un scan par clé/motifs n'est pas une garantie universelle ; relire les fichiers
sélectionnés avant le checkpoint et contrôler le diff indexé sans exposer les valeurs.
Le contrôle après retrait a examiné 78 fichiers candidats, aucun ignoré pour taille,
avec zéro correspondance de clé courante/motif recherché ; le diff check passe.

## Trois commits cohérents proposés à l'époque (plan historique supersédé)

Ils décrivent **l'état actuel effectivement prêt**, pas une reconstruction fictive
des étapes passées. Les dates seront celles de leur création future autorisée.

| Commit proposé | Fichiers ou portions à sélectionner | Cohérence requise |
|---|---|---|
| `feat: add versioned dense policy retrieval` | `embeddings/`, `retrieval/`, scripts index/search/verify_dense, tests dense, lock 3C, guide dense ; portions config/env example/pyproject/requirements/tests config liées au dense | Package + extras vector-tests/retrieval et configuration ensemble ; pas de cache/poids/collections dans Git |
| `feat: add grounded documentary generation and presentation` | `rag/` complet, script verify_groq, tests réponses/génération/présentation ; portions config/env example/pyproject/requirements liées à generation/langue/diagnostic | Inclure tous les contrats, résolveur, pipeline et présentation importés par le script ; toutes les dépendances nécessaires après commit 1 |
| `docs: close phase 3 and plan retrieval and agent milestones` | README ; audit, architecture, décisions, progression, plans, guides RAG/Groq/contrats/R05 ; nouveaux rapports clôture/phase4/agent/checkpoint ; ajustements AGENTS existants relatifs au fonctionnement actuel | Ne pas publier de résultats bruts, clés ou données ; distinguer historique, tests mocks et réel, implémenté et prévu |

Fichiers partagés : `.env.example`, `config.py`, `pyproject.toml`, `requirements.txt`
et tests de configuration ne peuvent pas être ajoutés aveuglément dans chaque
commit. Sélectionner les hunks par responsabilité, puis vérifier chaque état
indexé, y compris les imports et extras. Si cette séparation demande de créer
des états intermédiaires artificiels, préférer regrouper les deux commits de
fonctionnalités en un checkpoint cohérent, après revue, plutôt que publier un
commit cassé ou simuler un historique plus ancien.

Les documents d'avancement rapportent les essais historiques avec leurs dates
réelles ; les messages de commit n'affirment pas qu'ils avaient été créés à ces dates.

## Contrôles au moment d'une publication autorisée

1. Inspecter à nouveau `git status`, les candidats et le diff indexé ; aucune clé
   réelle dans `.env.example` et aucun fichier ignoré ajouté par force.
2. Vérifier le code/build de chaque checkpoint proposé et les tests pertinents.
   À la clôture du checkpoint, 214 tests réussissaient. Après R10, 217 tests
   réussissaient ; après R09, la suite complète en compte 231, avec Ruff et
   `pip check` valides. Une sélection partielle de hunks peut nécessiter ses propres
   contrôles.
3. Demander la validation du contenu concret avant création des commits selon
   AGENTS. Le présent document ne crée aucune autorisation de commit ou de push.
4. Si un push est ensuite demandé, consulter le distant, traiter les divergences
   sans réécriture destructive, et publier seulement après cette autorisation.

Pas de commande `git add .`, de commit automatique ou de push proposé comme
action à exécuter sans revue. Les futures phases 4 et 5 auront leurs propres
incréments ; aucun de leurs fichiers de production n'existe encore.

## Consolidation R11b — plan proposé le 16 décembre 2026

**Aucune commande de staging, commit ou push ci-dessous n'a été exécutée.**
HEAD reste 2658931. Les changements locaux existaient en grande partie à l'entrée ;
la séparation est fonctionnelle, pas une prétention à restaurer leur chronologie.
Les corrections d'encodage sont intégrées au futur commit R09 : ne pas publier
une version intermédiaire volontairement corrompue.

Les commandes de commit sont soumises à autorisation explicite. Avant chaque
commit : git diff --cached --check, git diff --cached --stat, revue du diff indexé
et vérification des imports/tests de l'état indexé. Les 301 tests finaux portent
sur le workspace complet, pas sur les cinq états intermédiaires proposés.

### 1. Audit de reprise

Titre proposé : docs: record recovery audit and phase roadmap

Fichiers partagés à sélectionner par sections exclusivement : README.md,
docs/PROJECT_AUDIT.md, PHASE3_CLOSURE.md, PROGRESS.md, PROJECT_PLAN.md,
ROADMAP.md, PHASE4_PLAN.md et GIT_CHECKPOINT.md.

Retenir l'audit du 15 décembre, le constat de publication du checkpoint 2658931,
la clôture phase 3, les limites réelles et la conception des phases suivantes.
Dans PROJECT_AUDIT, retenir l'audit avant « R10 — état après autorisation » et
la mise en perspective de l'historique ; exclure les ajouts R10/R09/R11a/R11b.
Dans PHASE3_CLOSURE, exclure le paragraphe « Après l'audit de reprise, R10... ».
Ne pas annoncer un jalon implémenté à ce stade ni inclure le présent plan final.

~~~powershell
git add -p -- README.md docs/PROJECT_AUDIT.md docs/PHASE3_CLOSURE.md docs/PROGRESS.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PHASE4_PLAN.md docs/GIT_CHECKPOINT.md
git diff --cached --check
# Après validation explicite seulement :
git commit -m "docs: record recovery audit and phase roadmap"
~~~

### 2. R10

Titre proposé : feat: version dense inference runtime contracts

Fichiers complets :
- src/ecommerce_assistant/embeddings/dense.py
- tests/test_dense_embeddings.py et tests/test_dense_retrieval.py
- tests/test_groq_generation.py, test_rag_answers.py, test_rag_presentation.py
- docs/DENSE_RETRIEVAL.md (ses ajouts actuels concernent le contrat dense v2).

Hunk obligatoire dans retrieval/dense.py : uniquement OWNER dense-v1 → dense-v2.
L'import combiné et les nouveaux contrats/filtres/rangs restent hors de ce commit.
Docs partagées : ADR-010 de DECISIONS et sections R10 (217 tests, intégration réelle
UNVERIFIED) dans les documents listés au commit 1. Exclure R09/R11a/R11b et ADR-011.

~~~powershell
git add -- src/ecommerce_assistant/embeddings/dense.py tests/test_dense_embeddings.py tests/test_dense_retrieval.py tests/test_groq_generation.py tests/test_rag_answers.py tests/test_rag_presentation.py docs/DENSE_RETRIEVAL.md
git add -p -- src/ecommerce_assistant/retrieval/dense.py docs/DECISIONS.md README.md docs/PROJECT_AUDIT.md docs/PHASE3_CLOSURE.md docs/PROGRESS.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PHASE4_PLAN.md docs/GIT_CHECKPOINT.md
git diff --cached --check
# Après validation explicite seulement :
git commit -m "feat: version dense inference runtime contracts"
~~~

### 3. R09

Titre proposé : feat: add reviewable retrieval dataset and encoding proposals

Fichiers complets :
- evaluation/data/questions.json, qrels.json, reference_answers.json
- evaluation/review/R09_HUMAN_REVIEW.md et R09_ENCODING_PROPOSALS.md
- src/ecommerce_assistant/evaluation/__init__.py, dataset.py, metrics.py, review.py
- scripts/render_r09_review.py et tests/test_evaluation_dataset.py.

evaluation/README.md est nouveau mais partagé : préparer git add -N puis git add -p ;
retenir le dataset, les métriques, la revue et les corrections d'encodage, exclure
les deux derniers paragraphes de comparaison Dense/BM25/Hybrid et leur commande
evaluate_retrieval.py (réservés à R11b). Le helper canonique citation_for existe
déjà au HEAD ; le module review ne dépend pas du futur service hybride.

Docs partagées : sections R09, 50/63/50 annotations en attente, 32 passages, 231
tests historiques et proposition de revue. Ne pas inclure runner.py ni ses tests.

~~~powershell
git add -- evaluation/data/questions.json evaluation/data/qrels.json evaluation/data/reference_answers.json evaluation/review/R09_HUMAN_REVIEW.md evaluation/review/R09_ENCODING_PROPOSALS.md src/ecommerce_assistant/evaluation/__init__.py src/ecommerce_assistant/evaluation/dataset.py src/ecommerce_assistant/evaluation/metrics.py src/ecommerce_assistant/evaluation/review.py scripts/render_r09_review.py tests/test_evaluation_dataset.py
git add -N -- evaluation/README.md
git add -p -- evaluation/README.md README.md docs/PROJECT_AUDIT.md docs/PROGRESS.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PHASE4_PLAN.md docs/GIT_CHECKPOINT.md
git diff --cached --check
# Après validation explicite seulement :
git commit -m "feat: add reviewable retrieval dataset and encoding proposals"
~~~

### 4. R11a

Titre proposé : feat: add versioned sparse BM25 retrieval

Fichiers complets :
- src/ecommerce_assistant/embeddings/sparse.py
- src/ecommerce_assistant/retrieval/filters.py, sparse.py et snapshot.py
- scripts/index_sparse_policies.py et search_sparse_policies.py
- tests/test_sparse_embeddings.py et test_sparse_retrieval.py
- pyproject.toml et docs/SPARSE_RETRIEVAL.md.

snapshot.py est affecté ici comme dépendance commune : sparse.py importe déjà
corpus_fingerprint. Son placement dans R11a évite un import cassé avant R11b,
sans prétendre que sa création historique a eu lieu à ce jalon.

Dans retrieval/dense.py, sélectionner uniquement :
1. Import de policy_metadata_filter.
2. Classe PolicySearchFilters.
3. Remplacement du filtre local must par policy_metadata_filter dans search.
Ne pas sélectionner import SparseEmbeddingSpec/corpus_fingerprint, FiniteFloat/
StrictInt, RetrievalMethod, extensions PolicyHit/PolicySearchResponse, rangs et
provenance de la réponse dense. Les hunks combinés imposent l'option e.

Docs partagées : sections BM25/R11a, limites et 261 tests historiques ; laisser
R11b et le présent plan final au cinquième commit.

~~~powershell
git add -- src/ecommerce_assistant/embeddings/sparse.py src/ecommerce_assistant/retrieval/filters.py src/ecommerce_assistant/retrieval/sparse.py src/ecommerce_assistant/retrieval/snapshot.py scripts/index_sparse_policies.py scripts/search_sparse_policies.py tests/test_sparse_embeddings.py tests/test_sparse_retrieval.py pyproject.toml docs/SPARSE_RETRIEVAL.md
git add -p -- src/ecommerce_assistant/retrieval/dense.py README.md docs/PROJECT_AUDIT.md docs/PROGRESS.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PHASE4_PLAN.md docs/GIT_CHECKPOINT.md
git diff --cached --check
# Après validation explicite seulement :
git commit -m "feat: add versioned sparse BM25 retrieval"
~~~

### 5. R11b et consolidation finale

Titre proposé : feat: fuse policy retrieval with RRF and preserve RAG provenance

Fichiers complets nouvellement ajoutés :
- src/ecommerce_assistant/retrieval/hybrid.py
- src/ecommerce_assistant/evaluation/runner.py
- scripts/search_hybrid_policies.py et evaluate_retrieval.py
- tests/test_hybrid_retrieval.py et test_evaluation_runner.py
- docs/HYBRID_RETRIEVAL.md et docs/R11B_REPORT.md.

Reste ciblé de retrieval/dense.py : import SparseEmbeddingSpec/corpus_fingerprint,
FiniteFloat/StrictInt, RetrievalMethod, rangs/scores/filtres/snapshots/contrats de
réponse ; ajouts rag/models.py, answers.py et pipeline.py.
Reste de evaluation/README.md : préparation de la comparaison et gating humain.
Docs : ADR-011, bilan R11b, 301 tests et intégrations UNVERIFIED, corrections des
formulations obsolètes et présent plan. Ne sélectionner aucun hunk indépendant
qui ne serait pas expliqué par cette répartition.

~~~powershell
git add -- src/ecommerce_assistant/retrieval/hybrid.py scripts/search_hybrid_policies.py tests/test_hybrid_retrieval.py tests/test_evaluation_runner.py docs/HYBRID_RETRIEVAL.md docs/R11B_REPORT.md
git add -N -- src/ecommerce_assistant/evaluation/runner.py scripts/evaluate_retrieval.py
git add -p -- src/ecommerce_assistant/evaluation/runner.py scripts/evaluate_retrieval.py
git add -p -- src/ecommerce_assistant/retrieval/dense.py src/ecommerce_assistant/rag/models.py src/ecommerce_assistant/rag/answers.py src/ecommerce_assistant/rag/pipeline.py evaluation/README.md README.md docs/DECISIONS.md docs/PROJECT_AUDIT.md docs/PHASE3_CLOSURE.md docs/PROGRESS.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PHASE4_PLAN.md docs/GIT_CHECKPOINT.md
git diff --cached --check
# Après validation explicite seulement :
git commit -m "feat: fuse policy retrieval with RRF and preserve RAG provenance"
~~~

Pour les fichiers partagés : s découpe, e permet de ne conserver que les lignes
décrites, n refuse un hunk. Ne pas ajouter un fichier partagé entier pour gagner
du temps. Le plan ne prépare aucun état intermédiaire dans l'index courant.
Les patches partiels doivent être validés au moment de leur création autorisée ;
aucun des cinq commits n'est déclaré testé comme commit indépendant.

## R11c — sixième commit proposé (16 décembre 2026)

Titre : feat(retrieval): add cross-encoder reranking and query rewriting

Le plan des cinq commits ci-dessus reste une proposition, pas un historique
réalisé. **Les portions R11c sont exclues des cinq premiers commits.**
runner.py et evaluate_retrieval.py, auparavant entièrement affectés à R11b,
sont maintenant partagés : utiliser add -N puis add -p, et non un ajout complet
dans R11b. Les commandes R11b ci-dessus ont été adaptées sur ces deux fichiers.

Fichiers nouveaux entièrement affectés à R11c :
- src/ecommerce_assistant/retrieval/traces.py, reranking.py, rewriting.py, advanced.py.
- scripts/search_reranked_policies.py.
- tests/test_reranking.py et tests/test_query_rewriting.py.
- docs/RERANKING_REWRITING.md.

Fichiers/hunks partagés à affecter à R11c :
- config.py : baseline reranker configurable, révision, tokens, N/batch et timeout rewrite.
- retrieval/dense.py : import traces, méthode hybrid_reranked, champs
  pre_rerank_rank/cross_encoder_score, reranking et rewrite.
- rag/models.py : traces R11c et invariants des réponses reclassées.
- rag/answers.py : copie des traces et scores R11c dans la réponse canonique.
- rag/pipeline.py : import/type AdvancedPolicyRetrievalService, paramètre rewrite
  et branche d'appel correspondante ; conserver les ajouts R11b au cinquième commit.
- evaluation/runner.py : EvaluationVariant/R11C_VARIANTS, paramètres variants,
  cinq configurations, temps de stages, fallbacks et provenance reranker/rewrite.
  Le garde humain et les trois modes antérieurs appartiennent à R11b.
- scripts/evaluate_retrieval.py : imports Advanced/reranker/rewriter, flags
  include-r11c/allow-rewrite-api et construction du service avancé.
- README, PHASE4_PLAN, PROGRESS, DECISIONS (ADR-012), ROADMAP, PROJECT_PLAN,
  présent complément Git : uniquement bilan, fonctionnalités et limites R11c.

Commandes proposées après validation explicite seulement :
~~~powershell
git add -- src/ecommerce_assistant/retrieval/traces.py src/ecommerce_assistant/retrieval/reranking.py src/ecommerce_assistant/retrieval/rewriting.py src/ecommerce_assistant/retrieval/advanced.py scripts/search_reranked_policies.py tests/test_reranking.py tests/test_query_rewriting.py docs/RERANKING_REWRITING.md
git add -p -- src/ecommerce_assistant/config.py src/ecommerce_assistant/retrieval/dense.py src/ecommerce_assistant/rag/models.py src/ecommerce_assistant/rag/answers.py src/ecommerce_assistant/rag/pipeline.py src/ecommerce_assistant/evaluation/runner.py scripts/evaluate_retrieval.py README.md docs/PHASE4_PLAN.md docs/PROGRESS.md docs/DECISIONS.md docs/GIT_CHECKPOINT.md docs/ROADMAP.md docs/PROJECT_PLAN.md
git diff --cached --check
git diff --cached --stat
# Après revue du contenu indexé et autorisation explicite :
git commit -m "feat(retrieval): add cross-encoder reranking and query rewriting"
~~~

Utiliser s puis e pour les hunks mêlant R11b/R11c ; ne pas indexer les changements
indépendants. Les 326 tests vérifient le workspace complet, pas six commits
intermédiaires inexistants. Revalider chaque état sélectionné lors du staging
autorisé. Aucun staging, commit ou push n'a été effectué dans cette mission.

## R11d — septième commit proposé (16 décembre 2026)

feat(evaluation): finalize retrieval benchmarking pipeline

Fichiers nouveaux : src/ecommerce_assistant/evaluation/results.py, reporting.py,
plotting.py ; scripts/plot_retrieval_results.py ; tests/test_evaluation_benchmark.py ;
docs/RETRIEVAL_BENCHMARK.md.

Hunks R11d des fichiers partagés :
- evaluation/metrics.py : MRR@K/AP@K, macro-agrégation, validation des cutoffs.
- evaluation/runner.py : extraction des contrats vers results.py, observations par
  question, erreurs, abstention, cutoffs compatibles, mesures et reproductibilité.
  Les fonctionnalités R11b/R11c doivent rester dans les commits proposés précédents.
- scripts/evaluate_retrieval.py : garde humain avant client, exports, cutoffs/contexte,
  option d'abstention existante et code de sortie non nul en cas d'erreurs.
- retrieval/dense.py : uniquement le champ retrieval_ms.
- retrieval/advanced.py : uniquement la mesure directe du temps de recherche.
- pyproject.toml : extra evaluation (l'extra sparse appartient à R11a).
- README, evaluation/README et docs PHASE4_PLAN, PROJECT_PLAN, ROADMAP, PROGRESS,
  PROJECT_AUDIT, DECISIONS (ADR-013) et GIT_CHECKPOINT : clôture technique et limites.

La redistribution des contrats du runner est propre à R11d : les patches R11b/R11c
doivent garder leurs définitions antérieures jusqu'à ce commit, et ne pas importer
results.py/reporting.py prématurément. Les anciens plans sont des propositions
fonctionnelles ; aucun état intermédiaire n'est actuellement indexé ou vérifié.
Les hunks mêlés et nouveaux fichiers partagés exigent édition manuelle des patches
et validation des imports/tests de chaque état avant tout commit autorisé.

Commandes proposées, non exécutées :
~~~powershell
git add -- src/ecommerce_assistant/evaluation/results.py src/ecommerce_assistant/evaluation/reporting.py src/ecommerce_assistant/evaluation/plotting.py scripts/plot_retrieval_results.py tests/test_evaluation_benchmark.py docs/RETRIEVAL_BENCHMARK.md
git add -p -- src/ecommerce_assistant/evaluation/metrics.py src/ecommerce_assistant/evaluation/runner.py scripts/evaluate_retrieval.py src/ecommerce_assistant/retrieval/dense.py src/ecommerce_assistant/retrieval/advanced.py pyproject.toml README.md evaluation/README.md docs/PHASE4_PLAN.md docs/PROJECT_PLAN.md docs/ROADMAP.md docs/PROGRESS.md docs/PROJECT_AUDIT.md docs/DECISIONS.md docs/GIT_CHECKPOINT.md
git diff --cached --check
git diff --cached --stat
# Après revue du contenu concret et autorisation de commit :
git commit -m "feat(evaluation): finalize retrieval benchmarking pipeline"
~~~
339 tests passent sur le workspace complet ; ne pas attribuer ce résultat à sept
commits intermédiaires non créés. Les résultats locaux, caches et secrets restent
exclus. Aucun staging, commit ou push réalisé ici ; aucune autorisation de publier
automatiquement le checkpoint global n'est déduite des permissions d'exécution.
