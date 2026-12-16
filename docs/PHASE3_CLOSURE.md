# Clôture de phase 3 — 19 novembre 2026

## Décision et critères existants

**Phase 3 clôturée sur ses critères fonctionnels convenus.** La mission autorise
la clôture et la conception suivante, pas l'implémentation de phase 4.

Le critère de `PROJECT_PLAN.md` est : ingestion PDF/TXT/MD, métadonnées, versions,
recherche dense et réponses citées. Le découpage 3A–3D précise les sources,
l'extraction/chunking/registre, l'index dense et la génération. Le benchmark
scientifique, MCP, agent et UI relèvent des phases suivantes ; ils ne sont pas
ajoutés comme conditions rétroactives de clôture.

| Critère convenu | Preuve disponible | Conclusion et limite |
|---|---|---|
| Sources synthétiques distinctes d'Olist | 8 documents DemoShop, catalogue et tests corpus | Terminé ; corpus de démonstration, pas politiques officielles |
| MD/TXT/PDF, chunks et provenance | Tests d'extraction de PDF textuels, offsets/pages/sections et splitter LangChain | Terminé hors ligne ; pas d'OCR ni de validation universelle des mises en page |
| Registre de versions séparé | SQLite documentaire, tests version bump, historique, retrait et rollback | Terminé ; Olist ne sert pas de registre |
| Embeddings et recherche dense | Qdrant réel 1.15.5, 32 points, 384D Cosine et snapshot vérifié en R05 | Terminé sur scénario local ; qualité générale/française non mesurée |
| Réponse documentaire citée | Retest R05.1 réel : HTTP 200, answered, 14 jours calendaires, RET-01 v1.0.0 | Terminé sur cette question ; pas un benchmark de génération |
| Références vérifiables et abstention | Canonical assembly, tests adversariaux et états typés | Terminé techniquement ; la pertinence et fidélité du texte restent à évaluer |

## Architecture réellement livrée

```mermaid
flowchart LR
    SRC[MD TXT PDF synthétiques] --> ING[Validation et extraction]
    ING --> CH[Chunks LangChain avec provenance]
    CH --> REG[(Registre SQLite versionné)]
    REG --> EMB[Sentence Transformers révision fixée]
    EMB --> Q[(Qdrant snapshots et alias)]
    Q --> RET[Recherche dense filtrée]
    REG --> VAL[assemble_answer]
    RET --> CTX[Contexte borné et prévalidé]
    CTX --> LLM[Prompt LangChain et ChatGroq]
    LLM --> ID[Sélection passage_id]
    ID --> D[Résolution canonique vers AnswerDraft]
    D --> VAL
    VAL --> A[StructuredAnswer]
    A --> P[Présentation FR EN avec avis de démonstration]
```

Il n'existe pas encore de graphe agent, de serveur/client MCP ou de frontend.
Le pipeline documentaire est utilisable par ses services et scripts CLI.

## Contrats et invariants conservés

- Le fournisseur retourne une sélection de passages complets, jamais une preuve
  faisant autorité. UUID, textes et métadonnées sont résolus dans les seuls hits.
- `CitationReference` reste complet ; `assemble_answer` compare les hits au
  registre actif complet et à l'EmbeddingSpec indépendant. Il refuse toute
  référence inconnue, hors contexte, citation altérée ou incohérence de snapshot.
- Pas de réparation silencieuse, de suppression de mauvaise citation ou de
  normalisation permissive des extraits. Les anciens payloads de transport sont refusés.
- États distincts `answered`, `insufficient_context`, `error` ; erreurs fournisseur
  séparées du manque de preuves. Retries bornés ; SDK sans retries supplémentaires.
- Collections publiées immuables, alias atomique, anciennes collections conservées,
  indexeur unique. Le contrôle n'apporte pas de transaction distribuée.
- Révision du modèle dense fixée, dimension/token limit et versions enregistrées.
  L'extension du contrat Transformers/tokenizers reste R10, explicitement planifiée.

## Améliorations de présentation de clôture

`rag/presentation.py` produit une vue d'un `StructuredAnswer` déjà validé.
L'avis de démonstration dépend uniquement de `citation.chunk.metadata.synthetic`,
pas de la mention que le LLM accepte ou non d'écrire. Il précède le corps dans
`render_text`; les références viennent exclusivement des objets canoniques.
Une absence de citations ne fabrique aucun avis ni source.

Le texte du modèle et les citations ne sont ni traduits ni réécrits par cette vue.
Les erreurs affichent un message technique localisé ; le statut et les données
canoniques restent identiques. Un modèle affirmant « officiel » ne supprime pas
l'avis synthétique ; cet avis n'est pas une correction sémantique de la réponse.

Le prompt v3 précise langue de question/consigne explicite, réponse factuelle en
1–3 phrases, traduction « retour pour changement d'avis » et absence de généralisation
en droit des consommateurs. `GROQ_RESPONSE_LANGUAGE=auto|fr|en` règle la préférence.
Le script propose `--language fr|en` et expose `presentation` à côté de `answer`.
Un consommateur doit utiliser la présentation pour afficher l'avis, ou dériver son
propre indicateur des mêmes métadonnées ; afficher uniquement `answer.text` l'omet.

Les tests prouvent la transmission des consignes de langue et la présentation
FR/EN avec un fournisseur simulé. **Aucun nouvel appel Groq** : la qualité réelle
du prompt v3 n'est pas revalidée. La preuve réelle R05.1 utilise le prompt v2.
Ce changement de présentation ne transforme pas cette preuve en essai réel de v3.

Le validateur `rag/answers.py` est inchangé pendant cette mission : empreinte
SHA-256 avant/après `EAB104E0F2B4CD9561988ED19D9ED3B6E413AFE7C83D15FFC239D45C2F68C2AD`.

## Résultats exécutés pendant la clôture

| Vérification | Résultat observé |
|---|---|
| Suite de référence, avant édition | 198 passed in 36.44s |
| Présentation et génération ciblées | 77 passed in 42.62s |
| Suite complète après édition | **214 passed in 50.81s**, zéro échec |
| Nouveaux cas | 16 : avis synthétique fiable, FR/EN, statuts, langue du prompt et citations intactes |
| Ruff final | Passe après correction de six longueurs de lignes |
| pip check | Aucune dépendance installée cassée |
| git diff --check | Code retour 0, sortie capturée sans afficher de configuration sensible |

Le Python WindowsApps a nécessité l'exécution autorisée hors sandbox. Pas
d'installation, de modèle téléchargé ou d'appel fournisseur. Aucun test de qualité
linguistique réelle n'est assimilé aux tests de configuration/prompt simulés.

## Preuves réelles antérieures réinspectées

Le rapport [R05_VALIDATION.md](R05_VALIDATION.md) et son artefact local ignoré
`data/processed/policies/r05_1-retest.json` ont été réinspectés : modèle servi
`openai/gpt-oss-20b`, HTTP 200, états du véritable assembleur observés,
RET-01 récupéré et version/snapshot/page/section conformes, quote exactement égal
au passage complet. Les compteurs reçus sont 1191 tokens entrée et 420 sortie.
Ils ne constituent pas une mesure générale de coût ou de performance.

La disponibilité courante des services n'a pas été retestée par une génération.
Les preuves portent sur les exécutions R05/R05.1 datées, pas sur une disponibilité
permanente. Les formulations maladroites et l'oubli de mention fictive dans la
réponse v2 sont conservés dans le rapport original.

## Matrice académique actualisée

FUNCTIONAL signifie testé dans le périmètre indiqué, PARTIAL une intégration ou
couverture limitée, MISSING du code absent et UNVERIFIED une exécution non confirmée.

| # | Composant | Statut | Preuve / travail restant |
|---|---|---|---|
| 01 | CSV/Excel | PARTIAL | Import CSV Olist testé ; Excel/générique absent |
| 02 | PDF | FUNCTIONAL | PDF textuels catalogués et fixtures réelles ; OCR absent |
| 03 | Métadonnées/gestion documentaire | FUNCTIONAL | Catalogue et registre versionné testés, sans UI |
| 04 | Chunking | FUNCTIONAL | Splitter LangChain, offsets et IDs testés |
| 05 | Embeddings | FUNCTIONAL | Lazy/cache/tokens testés ; encodeur réel utilisé en R05 |
| 06 | Vector store | FUNCTIONAL | Qdrant externe vérifié en R05, mémoire dans les tests |
| 07 | Recherche dense | FUNCTIONAL | Filtres et snapshots testés ; scénario réel daté, qualité globale non mesurée |
| 08 | BM25/hybride | MISSING | Phase 4, R11a/R11b préparés |
| 09 | Reranking | MISSING | Phase 4, R11c préparé |
| 10 | Citations | FUNCTIONAL | Assemblage exact, refus testés et RET-01 réel ; granularité passage complet |
| 11 | LLM/génération | PARTIAL | Un scénario réel v2 réussi ; langue/faithfulness générales et v3 réel UNVERIFIED |
| 12 | LangChain/LangGraph | PARTIAL | Splitter, prompt/chaîne LangChain réels ; LangGraph absent |
| 13 | Tool Calling | MISSING | Sélection documentaire structurée présente ; pas encore de sélection/exécution d'outils agent |
| 14 | Serveur/client MCP | MISSING | Phase 5 R07 ; aucun faux serveur assimilé au protocole |
| 15 | SQL/tabulaire | PARTIAL | Six analyses fixes vérifiées ; SQL libre contraint et langage naturel à construire |
| 16 | Sécurité outils | PARTIAL | Lecture seule des requêtes fixes et provenance ; sandbox SQL/MCP futur |
| 17 | Interface Web | MISSING | Présentation Python/CLI disponible ; pas de Streamlit |
| 18 | Frontend/backend | MISSING | Pas de parcours Web |
| 19 | Benchmark retrieval | MISSING | Smoke tests distincts d'un jeu annoté et de scores scientifiques |
| 20 | Benchmark génération | MISSING | Scénario réel daté, pas de campagne de faithfulness |
| 21 | Tests automatisés | FUNCTIONAL | 214 tests hors ligne ; E2E Web/agent absent |
| 22 | Docker/reproduction | PARTIAL | Qdrant vérifié ; pas d'application conteneurisée ni installation propre distante prouvée |
| 23 | GitHub/documentation | PARTIAL | Cinq commits locaux, nouveaux jalons non commités ; CI distante UNVERIFIED |

La conformité académique globale reste incomplète : la clôture de phase 3 ne
signifie pas que MCP, agent, UI et benchmarks sont livrés.

## Git et risques conservés — situation à la clôture du 19 novembre

L'audit a détecté une copie de clé dans `.env.example`, fichier candidat public.
Ce champ a été remis à vide sans afficher sa valeur ; `.env` est resté identique
(empreinte comparée en mémoire). Aucune occurrence de cette clé ou motif Groq
n'a été détectée dans les cinq versions historiques locales de ce modèle.
Les chemins `.env`, données, SQLite, caches et résultats R05 sont ignorés.
Un scan par clé courante/motifs n'est pas un détecteur universel de secrets.

Le dépôt n'est pas encore prêt à être déclaré publié : les jalons 3C et suivants
restent non commités. [GIT_CHECKPOINT.md](GIT_CHECKPOINT.md) propose une sélection
atomique sans antidatage ni réécriture. Aucun commit, stage ou push automatique.

### Mise à jour du 15 décembre 2026

Le checkpoint phase 3 a depuis été publié sur `main` dans le commit
`2658931579a5e91ef22de32c8d45302b8f1000d6`. Le push vers `origin/main` et
l'égalité du commit distant ont été vérifiés. Les informations ci-dessus décrivent
uniquement l'état historique à la clôture du 19 novembre ; voir
[GIT_CHECKPOINT.md](GIT_CHECKPOINT.md) pour le statut Git actuel.
Après l'audit de reprise, R10 a été autorisé et implémenté hors ligne ; ses tests,
son absence de validation Qdrant réelle et son statut d'intégration sont consignés
dans [PROGRESS.md](PROGRESS.md) et [PROJECT_AUDIT.md](PROJECT_AUDIT.md). Ces changements
postérieurs ne font pas partie du commit de clôture déjà publié.

Risques : parcours O(N) du snapshot plusieurs fois, pas d'isolation distribuée,
ancien stock de collections conservé, limites du contexte en caractères,
dépendances IA complètes non résolues, empreinte d'inférence à étendre en R10,
corpus anglais limité et absence d'évaluation globale. Ces limites sont explicites,
pas de nouvelles conditions rétroactives empêchant la clôture convenue.

## Suite autorisée et conception

L'utilisateur a choisi de conserver **phase 4 retrieval / phase 5 agent**.
[PHASE4_PLAN.md](PHASE4_PLAN.md) détaille les prochains sous-jalons et critères ;
[AGENT_DESIGN.md](AGENT_DESIGN.md) prépare SQL/MCP/LangGraph de phase 5 demandés.
Prochain sous-jalon recommandé : **R10, contrats d'inférence et de snapshot partagé**,
après validation explicite du démarrage de phase 4 ; puis préparation R09 et
**R11a / 4A, BM25 versionné**.
Aucun de ces composants n'a été implémenté pendant cette clôture.
