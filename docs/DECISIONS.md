# Décisions techniques

## ADR-001 — Package Python et installation progressive (13 novembre 2026)

Python 3.12.10 existe déjà dans `.venv` : on le conserve. Le code réutilisable est
installé depuis `src/ecommerce_assistant`. Le socle comprend Pydantic Settings et
python-dotenv ; pytest et Ruff sont des dépendances de développement. La pile IA
est déclarée dans un extra distinct. Les plages de versions ne prouvent pas une
compatibilité d'intégration ; elles seront verrouillées après résolution et tests.

## ADR-002 — Architecture locale et MCP réel

Streamlit et Python restent dans le venv ; seul Qdrant utilise Docker Compose.
Le transport MCP initial sera stdio avec le SDK officiel `mcp`, qui fournit
FastMCP. Pas de substitution par de simples outils LangChain. Pas de LangGraph
avant besoin démontré. Le serveur n'est pas implémenté dans le jalon initial.

## ADR-003 — Configuration, secrets et modèles

Configuration centralisée validée sans appel réseau à l'import. `.env` reste
local et exclu du suivi. `SecretStr` masque les représentations usuelles, sans
remplacer la discipline de journalisation. Les paramètres et identifiants des
modèles sont configurables. Le modèle initial proposé est `openai/gpt-oss-20b` :
les pages Groq le documentent, mais aucun appel authentifié n'a été effectué.
Il faudra tester séparément tool calling, synthèse structurée et gestion des
erreurs ; ne pas supposer leur combinaison dans une seule requête.

Sources consultées le 13 novembre 2026 :
- [Dépendances du cours](https://github.com/Nadjib23/AI-Engineering-Course/blob/main/requirements.txt)
- [Modèles Groq](https://console.groq.com/docs/models)
- [Sorties structurées Groq](https://console.groq.com/docs/structured-outputs)

Le README et les dépendances du cours ont été consultés ; l'accès aux scripts
du dossier labs via navigateur a échoué. Aucune revue détaillée de ces scripts
n'est donc revendiquée et aucun code du cours n'a été copié.

## ADR-004 — Provenance et expérimentation

Olist historique et politiques synthétiques sont indépendants. Les réponses
hybrides représentent une simulation explicitement identifiée. Aucun total
Olist, score retrieval ni résultat de génération n'est disponible actuellement.
Les annotations et résultats devront être traçables, versionnés et reproductibles.

## ADR-005 — Qdrant local

Image versionnée `qdrant/qdrant:v1.15.5`, configurable via l'environnement ; pas
de tag `latest`. Exposition HTTP sur localhost seulement et volume nommé pour
la persistance. La compatibilité avec le client et les opérations hybrides sera
testée en phase 3. Un changement d'image sera documenté avant expérimentation.

## ADR-006 — Import Olist sans dépendances supplémentaires

La phase 2 approuvée par l'utilisateur utilise `csv`, `sqlite3`, `Decimal` et
`datetime` de la bibliothèque standard. L'import se fait par lots, avec types et
clés explicites, transaction, index et contrôles d'intégrité. Les sorties de chaque
run sont nouvelles ; aucune base existante ni donnée brute n'est écrasée.

Les chaînes monétaires originales sont conservées et doublées de centavos entiers.
Les champs vides deviennent NULL, sans imputation ni suppression. Les dates sont
validées mais ne reçoivent aucun fuseau inventé. Chaque source est identifiée par
SHA-256, contrôlé avant/après les traitements. Le détail des types et règles figure
dans [DATA_SCHEMA.md](DATA_SCHEMA.md).

Les constats réels justifient l'absence de contrainte d'unicité sur `review_id` et
sur les préfixes de géolocalisation. Une clé technique traçable à l'enregistrement
CSV est ajoutée dans ces deux tables. Les 13 produits sans traduction sont
conservés ; cette relation reste logique avec jointure externe, sans FK imposée.
Les six relations commandes/clients/articles/produits/vendeurs/paiements/avis
sont imposées et ne présentent aucune violation dans ce run.

Les prix, frais et paiements ne sont pas assimilés à un revenu net. Les requêtes
fixes agrègent les sources séparément pour éviter la multiplication des montants
par jointure. Le calcul de retard compare les timestamps exacts, choix documenté.
Les six groupes de résultats ont été vérifiés contre des calculs CSV indépendants,
avec égalité exacte sauf tolérance absolue de 1e-7 jour sur la moyenne des durées.
Le SQL libre généré par LLM reste réservé à la phase 5 et à ses protections propres.

## ADR-007 — Sources documentaires avant indexation (14 novembre 2026)

La phase 3 avance pas à pas pour rendre chaque maillon compréhensible. Le sous-jalon
3A crée huit politiques synthétiques DemoShop en anglais, leur catalogue Pydantic
et une lecture Markdown sans installation supplémentaire ni service externe.
Les sections ont des identifiants globaux pour les futures citations et les renvois.
Les métadonnées déclarent la version 1.0.0 et la date d'effet fictive du 14 novembre 2026.

Les hashes portent sur les octets ; les fins de ligne sont harmonisées seulement
en mémoire. Les lignes et sections sont conservées, sans numéro de page artificiel.
Le chargeur refuse les sources non cataloguées, les identifiants ambigus, les doublons
exacts et les renvois cassés. Ce catalogue de sources actives ne remplace pas un
registre d'ingestion, l'historique des versions ou le remplacement des anciens vecteurs.
Ces fonctions, ainsi que PDF/TXT et LangChain, viendront aux sous-jalons suivants.

Les règles sont un scénario explicite, indépendant d'Olist. Les comparaisons de délais
doivent distinguer achat→livraison et expédition→livraison, jours calendaires et ouvrés.
Les textes contiennent des informations absentes explicites pour préparer l'évaluation
de l'abstention, sans constituer déjà un jeu de benchmark annoté et validé.

## ADR-008 — Extraction, chunks et registre transactionnel

Le sous-jalon 3B installe uniquement l'extra `documents` : pypdf et
langchain-text-splitters avec leurs dépendances. Le splitter récursif est appliqué
par section Markdown ou page PDF, en caractères. Les TXT ont une unité textuelle.
Les positions sont vérifiées par comparaison exacte au texte extrait ; les métadonnées
conservent version, hash, source et date d'ingestion. Aucun numéro de page n'est
inventé pour un TXT/Markdown. Les PDF chiffrés ou entièrement sans texte sont refusés.

Le registre SQLite est indépendant de la base Olist, identifié par application_id
et user_version pour éviter un emploi accidentel d'une autre base. Une transaction
porte sur tout le catalogue actif. Les revisions et chunks historiques restent
conservés ; seuls les pointeurs actifs changent. Les modifications source/métadonnées
requièrent une hausse de version ; un changement de découpage crée une révision
technique. La configuration et les versions des bibliothèques participent aux IDs.

La désactivation locale fournit des IDs retirés à titre de delta, sans constituer un
journal persistant de synchronisation Qdrant. Le futur indexeur doit réconcilier tous
les IDs actifs pour être reprenable après échec et retirer les vecteurs obsolètes.

Documentation primaire consultée lors de l'implémentation :
- [Splitter récursif LangChain](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter)
- [Extraction de texte pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)

Versions réellement installées/testées : langchain-text-splitters 1.1.3, pypdf 6.21.4.
Le relevé exact est conservé dans `requirements-phase3b.lock.txt` ; le reste de la
pile IA n'est pas encore installé ou validé.

## ADR-009 — Embeddings fixés et snapshots Qdrant publiés atomiquement

La phase 3C utilise Sentence Transformers local CPU. Le modèle all-MiniLM-L6-v2
est fixé à la révision Hugging Face `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`.
Les vecteurs normalisés ont 384 dimensions ; la limite configurée de 256 tokens
est vérifiée avant encodage pour refuser une troncature silencieuse. Le chargement
est lazy et réutilisé par instance. Les téléchargements sont explicites ; les
recherches utilisent le cache local sans jeton d'authentification.

L'extra `retrieval` installe l'inférence ; `vector-tests` ajoute seulement le client
Qdrant aux dépendances des tests hors ligne. Le client est limité à la série 1.15
pour correspondre au serveur 1.15.5. Torch CPU a été installé depuis son index
officiel. Le relevé Windows complet est `requirements-phase3c.lock.txt`.

Le snapshot inclut le texte et les métadonnées exactes des chunks actifs ainsi que
la configuration et les versions de l'encodeur. Une nouvelle collection est remplie
et vérifiée avant de publier un alias Qdrant en une seule opération. Les anciennes
collections restent conservées pour audit. Elles ne sont plus recherchées par
l'alias actif ; aucune suppression destructive n'est automatique.

La recherche vérifie la cohérence du registre avant/après la requête et la provenance
de chaque résultat. Il n'y a pas de transaction distribuée ou verrou multi-indexeurs ;
le scénario local procède avec un seul indexeur à la fois. La similarité cosinus
ne constitue pas une confiance en la réponse ; l'abstention reste à traiter en 3D.

Références primaires consultées :
- [Révision du modèle sur Hugging Face](https://huggingface.co/api/models/sentence-transformers/all-MiniLM-L6-v2)
- [SentenceTransformer](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html)
- [Collections et alias Qdrant](https://qdrant.tech/documentation/manage-data/collections/)

Trois exemples réels anglais ont retrouvé les sections attendues dans le top 3,
avec la section générale de remboursement au deuxième rang. Ce sont des essais
fonctionnels sélectionnés à la main, pas le benchmark académique complet.

## 19 novembre 2026 — Vérifier tout le snapshot lors de la recherche

L'audit a reproduit quatre cas où un résultat valide masquait un passage supprimé,
ajouté ou modifié ailleurs dans la collection, y compris pendant une requête.
La vérification de l'alias et des seuls hits ne suffisait donc pas à garantir
l'accord entre registre et index.

La recherche compare désormais tous les identifiants et payloads au snapshot
attendu, ainsi que le schéma vectoriel, avant encodage et après la requête.
Elle refuse l'anomalie sans réparer ni supprimer une collection automatiquement.
Les quatre régressions échouaient avant correction ; les 90 tests passent après.

Ce contrôle lit deux fois les payloads complets : coût linéaire accepté pour
32 passages, à mesurer avant montée en charge. Il ne recalcule pas les vecteurs
et n'apporte pas de transaction distribuée. L'indexeur reste unique et les
collections publiées doivent rester immuables. Le moteur Docker arrêté empêche
la revalidation du serveur réel pendant cette session.

L'architecture et l'ordre des phases restent inchangés. La roadmap propose le
MVP avant les enrichissements ; tout changement d'ordre des phases nécessitera
validation. Voir [l'audit](PROJECT_AUDIT.md) et [la roadmap](ROADMAP.md).

## 19 novembre 2026 — Contrat 3D hors ligne, sans fournisseur

La mission autorise uniquement représentation, assemblage et validation des
réponses documentaires. Nous ajoutons `rag/models.py` et `rag/answers.py` au
package existant, sans extra, modèle, service ou architecture parallèle.

Le fournisseur futur produira `AnswerDraft`, avec claims de citations. L'application
fournira indépendamment les chunks actifs complets et le contrat embeddings.
`assemble_answer` recalcule le snapshot avec la fonction existante et vérifie tous
les hits, puis autorise seulement les citations de ces hits. Les claims ne font
jamais autorité pour reconstruire une source. Le texte, document/version,
page/section et extrait exact doivent être cohérents ; sinon l'assemblage échoue.

Les références affichées sont dérivées de `citation_for` et de la provenance
canonique. Déduplication après validation par `(chunk_id, quote)`, tri lexical et
numérotation stable ; les champs libres d'affichage d'un hit ne sont pas utilisés.
Les états réponse/abstention/erreur ont des invariants distincts et des codes
d'erreur bornés. La sortie sérialisée peut être relue et ses invariants internes
recontrôlés ; cela ne remplace pas une réautorisation contre le registre.

La validation technique n'est pas une preuve de faithfulness. Le snapshot complet
est reparcouru localement sans appel Qdrant supplémentaire ; aucun coût de service
n'est inventé. Le guide propose un protocole de mesure avant éventuelle mise en
cache immuable avec invalidation contrôlée.

Résultats : 47 nouveaux tests hors ligne passent, suite complète à 137 tests.
Groq/LangChain génération, retries fournisseur, MCP, agent et UI restent les
prochains jalons. Voir [STRUCTURED_ANSWERS.md](STRUCTURED_ANSWERS.md).

## 19 novembre 2026 — R04b : LangChain/Groq et assemblage obligatoire

Ajouter un extra `generation` indépendant de la pile `ai` complète, avec
langchain-groq 1.2.1, SDK groq 1.7.0 et langchain-core >=1.8.2,<2. Résolution
à blanc puis installation locale réussies ; core installé en 1.8.3. Les anciens
locks restent des relevés historiques. Aucune compatibilité de la pile IA
complète ou d'une reconstruction distante n'est déduite de cette étape.

Le prompt LangChain `documentary-fr-v1` sépare instructions système et contexte
documentaire JSON non fiable. Conserver un préfixe de passages complets sous
budget, dans l'ordre, et réduire le sous-ensemble autorisé à la citation aux seuls
passages transmis. Ne pas tronquer les preuves et ne pas placer de Settings ou
secret dans le contexte. Les politiques synthétiques restent explicitement fictives.

Utiliser `with_structured_output(..., method="json_schema", strict=True,
include_raw=True)` avec transport minimal : toutes propriétés requises, pas de
defaults implicites, localisations nullables. Convertir vers `AnswerDraft` puis
appeler le validateur canonique existant ; aucune nouvelle logique concurrente de
validation des références. Prévalider aussi avant divulgation et revérifier le
registre après la latence LLM. Une citation invalide rejette la réponse entière.

Le modèle par défaut `openai/gpt-oss-20b` est toujours annoncé compatible strict
dans la documentation officielle consultée. L'inspection du code installé montre
que langchain-groq 1.2.1 retire strict=True pour les noms autres que GPT-OSS 20B
et 120B. Refuser les autres modèles avant appel au lieu d'accepter ce repli
silencieux. Le réglage reste configurable entre ces modèles vérifiés ; extension
soumise à preuve de la requête transmise et compatibilité documentée.

Le SDK ne retente pas (`max_retries=0`). Le pipeline possède un budget explicite
1–3, par défaut 2, uniquement pour timeout, connexion, 429 et 5xx. Pas de réparation
des citations ni de retry des erreurs de format, d'authentification ou de requête.
Absence de preuves et erreurs techniques ont des états distincts. Retourner des
catégories fixes et seulement les compteurs d'usage disponibles ; désactiver
le tracing LangSmith dans l'invocation. Les références d'affichage restent calculées.

L'ajout optionnel `StructuredAnswer.generation` conserve les usages R04a existants.
Les tests utilisent le vrai parseur LangChain et SDK Groq via HTTP simulé et
Qdrant en mémoire ; 47 nouveaux tests, 184 tests totaux passent. Aucun résultat
réel n'est inféré des mocks. Le script de smoke réel exige --run, force une seule
tentative et refuse téléchargements/réindexations implicites. Son précontrôle
signale `UNVERIFIED/groq_key_absent` ; aucune génération réelle effectuée.

Une citation valide ne prouve toujours pas la faithfulness ni la résistance
sémantique aux injections. Sources, configuration et limites dans
[GROQ_GENERATION.md](GROQ_GENERATION.md). Prochain jalon : R05, puis validation
de clôture de la phase 3 avant phase 4.

## 19 novembre 2026 — R05 : ne pas charger une clé depuis le modèle versionné

La clé annoncée comme configurée n'est pas disponible dans Settings : `.env` et
la variable du processus sont absents ; seule `.env.example` a une valeur non vide.
Conserver la frontière existante : le modèle versionné n'est pas une source de
secrets pour l'application. Aucun repli automatique et aucune copie de clé par
l'agent, conformément à l'interdiction utilisateur de modifier les secrets.
L'utilisateur configure lui-même `.env` local et confirme la disponibilité.

Remettre l'infrastructure en service est autorisé par R05 : Docker Desktop puis
Qdrant ont été démarrés après autorisation, sans suppression de volume/collection.
Le serveur et le modèle dense réels sont validés sur le scénario documentaire.
Le script --run a néanmoins arrêté la génération avant API, clé missing.

Classer la tentative R05 **BLOCKED**, pas VALIDATED/PARTIAL : zéro requête Groq,
aucune réponse réelle, malgré Qdrant opérationnel et 184 tests hors ligne réussis.
Les preuves d'infrastructure et de génération sont conservées séparément dans
des rapports locaux ignorés ; le rapport lisible est
[R05_VALIDATION.md](R05_VALIDATION.md). Aucun défaut de code justifiant un
affaiblissement des citations ou une répétition d'appel n'a été constaté.

## 19 novembre 2026 — R05.1 : sélectionner des passages canoniques, pas retaper leurs extraits

La cause ne pouvait pas être déduite des seuls compteurs du premier échec, dont
le brouillon était perdu. Ajouter des diagnostics sûrs avant de changer le prompt :
codes d'erreur internes bornés, exposition facultative via --diagnostics, aucun
prompt/brouillon brut. Les messages et contrôles existants sont préservés.

Après autorisation de deux appels maximum, le diagnostic réel a confirmé : HTTP
200, mêmes UUID dans contexte et hits, métadonnées conformes ; seul l'extrait
échoue (`excerpt_mismatch`), avec égalité après réduction d'espacement. La
validation exacte a donc correctement refusé une transcription différente du modèle.

Ne pas normaliser les citations pour les faire passer. Le protocole transport v2
demande seulement l'UUID d'un passage complet. L'application résout cette sélection
dans les seuls hits transmis, conserve leur texte intégral et métadonnées, puis
utilise toujours le validateur contre le snapshot indépendant. Les anciens champs
d'extrait et métadonnées libres sont refusés, pas ignorés ou réparés. La citation
complète reste vérifiable, avec une granularité de passage plutôt que de sous-extrait.

Ce choix traite la tâche de recopie mécanique démontrée défaillante. Il ne prouve
ni l'entailment de la réponse ni la qualité de langue. Un identifiant inconnu ou
non transmis reste refusé ; versions, page, extrait et snapshot des AnswerDraft
restent stricts. Aucun changement d'architecture ou de dépendance.

Après 198 tests réussis, le second appel réel a répondu 14 jours calendaires et
cité RET-01 exactement, HTTP 200 et assemble_answer observé. Les deux appels
autorisés sont consommés ; pas de troisième appel pour corriger le style français
ou l'absence de mention fictive, conservés comme limites. Voir le rapport R05.

## 19 novembre 2026 — Clôture fonctionnelle et présentation fondée sur la provenance

Clôturer la phase 3 sur ses critères existants, pas sur des conditions ajoutées
après sa réalisation. Les preuves du scénario réel v2 et les tests offline sont
distingués de l'évaluation scientifique et de la conformité globale du projet.
L'utilisateur confirme phase 4 retrieval, phase 5 SQL/MCP/agent ; préparation
architecturale autorisée, implémentation majeure toujours à valider.

L'indication synthétique ne doit pas dépendre du modèle. Une vue de présentation
séparée calcule l'avis depuis les métadonnées des citations validées ; elle conserve
corps, statuts et références canoniques. Aucune nouvelle validation concurrente,
aucune normalisation ou réparation des références ; le validateur est inchangé.
La future UI devra utiliser la vue ou dériver le même indicateur de provenance.

Le prompt v3 précise langue et concision, sans réécrire les réponses historiques.
Préférence auto/fr/en et présentation FR/EN explicites ; les tests vérifient le
câblage et les états, pas la qualité réelle du LLM. Aucun nouvel appel Groq.
214 tests passent. La preuve réelle R05.1 reste une preuve du prompt v2.

Une copie de clé dans le modèle public .env.example a été retirée, avec .env
local inchangé et sans afficher sa valeur. Les fichiers candidats sont revérifiés
avant toute proposition de publication ; aucune clé ou preuve brute destinée à Git.
Les checkpoints proposés décrivent l'état actuel, sans falsifier les dates des jalons.

Préparer R10 avant l'index sparse : le contrat dense actuel et son fingerprint
ne prouvent pas un index hybride. Préserver le dense, les anciennes collections,
les UUID, filtres et refus de mismatch pendant la future extension. La phase 5
exigera SELECT parsé, allowlist, authorizer et limites avant exposition MCP, puis
un vrai client/protocole et un graphe borné. Aucun de ces outils n'est ajouté ici.

## ADR-010 — Empreinte dense v2 avec versions des bibliothèques d'inférence (15 décembre 2026)

Après autorisation explicite de R10, `EmbeddingSpec` enregistre les versions
Transformers et Tokenizers en plus de Sentence Transformers et Torch. Ces champs
sont inclus automatiquement dans `snapshot_fingerprint`. L'owner dense passe à
`ecommerce-assistant/dense-v2` afin que le contrat modifié ne puisse pas réutiliser
un snapshot de l'ancien format.

Un changement de version invalide le snapshot : la prochaine synchronisation devra
construire et vérifier une nouvelle collection avant de basculer l'alias. Les
anciennes collections ne sont pas supprimées. Les tests in-memory couvrent le
changement de fingerprint, la migration d'un alias dense v1 et la rétention de
l'ancienne collection. Le serveur réel n'étant pas disponible, aucune migration
Qdrant réelle n'est déclarée validée.

Aucune dépendance directe n'est ajoutée : `sentence-transformers` requiert
Transformers et Tokenizers, et le lock 3C capture les versions observées
(Transformers 5.23.0, Tokenizers 0.23.3). Le contrat sparse/hybride reste à
spécifier après vérification de FastEmbed ; R10 ne prétend pas ajouter BM25.

## ADR-011 — Fusion RRF et corpus logique commun (16 décembre 2026)

Réutiliser DensePolicyIndex et SparsePolicyIndex avec leurs alias/snapshots
distincts, et comparer un corpus_fingerprint indépendant des modèles. Le helper
hash tous les chunks actifs (texte et métadonnées complètes), pas seulement
les résultats retournés. Les contrats d'inférence et chaque snapshot de branche
restent vérifiés séparément ; un identifiant dense n'est pas une preuve hybride.

Fusion par UUID avec somme 1/(c+rang), c=60, égalités par meilleur rang puis UUID.
Conserver les scores et rangs d'origine sans addition de cosinus/BM25. Refuser
explicitement les incohérences de corpus, contenu, filtres et provenance ; ne pas
transformer une panne technique en abstention. Les preuves rejoignent le même
assemble_answer et l'adaptateur LangChain/Groq, sans seconde chaîne concurrente.

R09 reste PENDING_HUMAN_REVIEW. Les remplacements textuels perdus font l'objet
de propositions linguistiques documentées ; la sonde us-ascii reproduit un
mécanisme de perte sans prouver son origine historique. Aucun score de qualité
publié. Tests avec Qdrant mémoire et encodeurs factices ; réel UNVERIFIED.

## ADR-012 — Reranking sans réindexation et réécriture extractive (16 décembre 2026)

R11c ajoute un service d'exécution au-dessus des index existants : RRF fournit
au plus N candidats au CrossEncoder, qui conserve les preuves et classe par logits
bruts, puis par rang antérieur/UUID en cas d'égalité. Baseline anglaise MiniLM-L6
épinglée, CPU/batching/cache local-only, erreurs explicites et contrôle de tokens.
Le modèle et sa révision restent configurables ; une alternative mMARCO multilingue
est documentée sans installation ou sélection automatique.

La réécriture LangChain/Groq reste indépendante des quatre modes. Pour conserver
les contraintes sans prétendre vérifier sémantiquement une paraphrase libre,
le LLM extrait un focus de la question ; le code conserve la question complète
et ajoute seulement ce focus vérifié. Un appel maximum, timeout et aucune API
sans opt-in. Les échecs gardent la question originale avec un statut explicite.
Le reranker et le générateur reçoivent toujours la question originale.

Le runner prépare cinq variantes et trace les temps de chaque étape et les
fallbacks. Aucun gain de pertinence annoncé sans revue humaine R09 et inférences
réelles. Un seul pipeline de génération et validateur canonique sont conservés.

## ADR-013 — Benchmark reproductible et clôture technique distincte (16 décembre 2026)

Finaliser le runner existant plutôt qu'un second pipeline : recherche à profondeur
maximale puis métriques par préfixes, mêmes questions/filtres pour cinq variantes.
MRR et AP sont aussi calculés par K ; les conventions sont documentées et vérifiées
manuellement. Les erreurs sont des observations distinctes ; les moyennes de
pertinence ne couvrent que les tentatives answerable réussies avec effectifs visibles.

Distinguer N candidats, profondeur d'évaluation et plafond de contexte LLM prévu.
Ne pas déduire une abstention d'un résultat vide : réutiliser generate_answer en
option pour les cas sans réponse, sinon marquer non évalué. Mesurer directement
retrieval, reranking et rewriting, conserver moyenne/médiane/p95 et fallbacks.

Exporter en UTF-8 les observations, synthèses et métadonnées versionnées dans un
répertoire neuf ignoré par Git. Les figures exigent un run réel complet ; refuser
fixtures et erreurs. Réserver test à l'évaluation finale ; la CLI exige tout le
development validé humainement avant tout client/API/modèle.

La phase 4 est clôturée techniquement hors ligne après R11d, sans validation
scientifique fictive. Docker/Qdrant, caches BM25/CrossEncoder et revue R09 restent
bloquants au benchmark réel. Proposer R06 sans le commencer automatiquement.

## D-final-01 — Réutiliser les services et un transport MCP réel

Le graphe appelle exclusivement les trois outils via le SDK officiel stdio. Les services SQL et retrieval restent modulaires ; aucune API FastAPI supplémentaire. La génération reste dans le parent, et le serveur reçoit un environnement minimal sans clé Groq. Les citations utilisent toujours l’assemblage canonique.

## D-final-02 — Qdrant local persistant comme démonstration explicite

Le moteur Docker ne répondant pas, le client accepte un chemin local explicite. Cette option est affichée dans l’interface et les preuves ; elle ne valide pas Qdrant Server. Les snapshots, alias et révisions sont vérifiés sans suppression des anciennes collections. Ne pas utiliser ce dossier comme serveur concurrent.

## D-final-03 — Deux modes de démonstration clairement nommés

Le mode sans API utilise routage/catalogue déterministes et extraits documentaires, avec de vrais outils MCP. Le mode live utilise LangChain/Groq. Les probes réels ont consommé le plafond autorisé de 20 appels ; l’interface reste sans API par défaut. Aucun nouveau budget n’est implicitement autorisé par un script.

## D-final-04 — Refuser la clôture scientifique sans annotations humaines

R09 et les 20 cas agent restent candidats. Les deux membres doivent approuver les références, puis exécuter développement et test gelé. Validité des citations, similarité lexicale, jugement factuel et accord humain restent des mesures séparées. Aucun score ou graphique issu des fixtures n’est présenté comme résultat du projet.

## D-final-05 — Supports autonomes et limites de vérification

Le moteur de présentation natif et le navigateur automatisé étaient indisponibles. Un deck HTML de 14 diapositives, éditable et imprimable, est livré avec les notes et le scénario sans API. La syntaxe JavaScript et la structure sont vérifiées ; une revue visuelle manuelle reste obligatoire. Aucun PPTX ni capture n’est inventé.

## D-final-06 — Historique local honnête

Le travail préexistant interdépendant est conservé dans un commit de consolidation, sans fabriquer de dates ni rejouer artificiellement les anciens jalons. Les nouveaux modules séparables sont committés par périmètre après contrôles. Aucun historique publié n’est réécrit et aucun push n’est effectué.
