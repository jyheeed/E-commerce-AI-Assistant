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
