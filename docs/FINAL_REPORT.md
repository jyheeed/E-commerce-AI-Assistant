# Rapport technique — E-commerce Data & Policy Assistant

**Jihed Zouaghi et Eya Gharam — livraison locale du 17 décembre 2026.** Ce rapport décrit l’implémentation et les preuves disponibles. Une démonstration réussie n’est pas assimilée à une évaluation scientifique.

## 1. Introduction générale

L’assistant réunit l’analyse de transactions structurées et la consultation de documents métier. L’objectif est de fournir une réponse dont l’utilisateur peut examiner les preuves : tableau issu d’une requête SQL pour Olist, passage identifié et versionné pour DemoShop. La livraison comprend le package Python, l’interface, les tests, les runners d’évaluation et les supports de soutenance.

La partie applicative fonctionne localement. La clôture académique complète reste conditionnée à la revue humaine puis aux campagnes expérimentales, qui ne sont pas exécutées sur des annotations non validées.

## 2. Contexte et problématique

Un système analytique classique répond aux questions chiffrées mais ne justifie pas une règle de retour. Un moteur documentaire retrouve cette règle mais ne compte pas les commandes en retard. L’application choisit les outils adaptés, traite les pannes distinctement d’une absence de preuve et rend visibles les sources.

Le cas hybride rapproche volontairement deux sources sans relation historique établie : transactions Olist et règles d’une entreprise fictive. Ce rapprochement est une démonstration pédagogique, jamais une affirmation sur les conditions réellement applicables aux commandes Olist.

## 3. Objectifs

Les objectifs techniques sont l’import reproductible des données, l’ingestion documentaire versionnée, quatre stratégies de recherche, une réécriture optionnelle, la génération citée, le SQL sécurisé, un véritable transport MCP et un agent LangGraph borné. Les objectifs de présentation sont une interface utilisable, une installation documentée et une soutenance reproductible.

L’objectif scientifique est une comparaison sur des annotations humaines gelées, avec distinction développement/test, erreurs techniques, abstentions et latences. Cet objectif dispose d’outils exécutables mais pas encore de résultats validés.

## 4. Analyse des besoins

Les utilisateurs doivent poser des questions FR/EN, consulter une preuve et explorer les analyses et documents. Les routes sont DOCUMENTARY, ANALYTICS, HYBRID et OUT_OF_SCOPE. Une question ambiguë ou opérationnelle portant sur une commande actuelle appelle une clarification : le système possède un historique, pas un suivi commercial en temps réel.

Les contraintes non fonctionnelles portent sur l’absence d’écriture SQL, les budgets bornés, la confidentialité de la clé API, la traçabilité et le fonctionnement sans téléchargement implicite. Les erreurs externes sont affichées comme telles et ne deviennent pas des réponses « sans résultat ».

## 5. Dataset Olist

Neuf CSV sources alimentent neuf tables SQLite. La base réellement vérifiée contient **99 441 commandes**. Le dictionnaire métier expose les colonnes autorisées, relations et unités. Commandes, articles, paiements et clients n’ont pas le même grain ; une jointure articles/paiements non maîtrisée multiplie les montants.

Les montants internes `*_cents` sont des centavos BRL. Valeur des marchandises, fret et paiements sont des mesures distinctes. Une commande peut appartenir à plusieurs catégories ; un total par catégorie ne doit donc pas être présenté comme un nombre global de commandes uniques.

## 6. Corpus DemoShop

Le corpus synthétique comporte huit politiques et **32 passages actifs**. Il couvre notamment retours, remboursements, livraison, paiement et garantie. Les textes sont en anglais, tandis que les questions candidates sont équilibrées entre français et anglais.

Chaque politique déclare identité, catégorie, version, langue, date d’effet et caractère synthétique. Les avis de démonstration sont conservés jusqu’à l’interface. Aucun texte n’est présenté comme une politique officielle Olist.

## 7. Architecture globale

```mermaid
flowchart LR
    UI[Streamlit] --> G[LangGraph]
    G --> C[Client MCP]
    C -->|SDK officiel / stdio| S[Serveur MCP]
    S --> SQL[SQLite Olist / lecture seule]
    S --> Q[Qdrant Dense + Sparse]
    Q --> R[RRF puis CrossEncoder]
    S --> G
    G --> L[LangChain / Groq parent]
    L --> V[Validation des preuves]
    V --> UI
    REG[Registre documentaire séparé] --> Q
    REG --> V
```

Le serveur MCP est un sous-processus Python fixe ; il ne reçoit pas la clé Groq. La classification et la génération restent dans le parent. Le backend de démonstration est Qdrant local persistant, explicitement sélectionné ; il ne constitue pas une validation Qdrant Server.

## 8. Préparation des données

Le pipeline lit les CSV immuables, valide types et relations, conserve les montants dans une représentation maîtrisée et produit la base et un rapport qualité. Il refuse d’écraser une sortie existante. Les entrées brutes, bases et caches restent exclus du dépôt.

Six analyses SQL ont été comparées aux calculs indépendants sur CSV : commandes par année, paiements, catégories, totaux articles, statuts et livraison. La dernière vérification trouve une intégrité SQLite `ok`, zéro violation de clé étrangère et un hash de base inchangé après les analyses.

## 9. Gestion documentaire et métadonnées

MD, TXT et PDF textuels sont chargés puis découpés avec LangChain. Le registre SQLite des révisions est séparé d’Olist. Le manifeste représente tout le corpus actif ; une modification sémantique de source ou de métadonnées exige une nouvelle version.

Les UUID de passages et métadonnées permettent de retrouver document, version et section, lignes ou page. L’ingestion réutilise les révisions inchangées et conserve l’historique. Les PDF sans texte et chiffrés sont refusés ; l’OCR n’est pas implémenté.

## 10. Pipeline RAG

Une requête sélectionne des passages dans un snapshot vérifié. Le contexte envoyé au modèle est borné. La sortie structurée sélectionne des identifiants de passages ; l’assemblage reconstruit les citations depuis le registre canonique, plutôt que d’accepter une source rédigée librement par le modèle.

```mermaid
flowchart LR
    Q[Question originale] --> RW[Réécriture optionnelle]
    RW --> RET[Retrieval filtré]
    RET --> CTX[Contexte borné]
    CTX --> GEN[AnswerDraft structuré]
    GEN --> VAL[Validation UUID / snapshot / citation]
    VAL --> A[StructuredAnswer ou abstention]
```

La validité d’un UUID ou d’un extrait n’établit pas que toutes les affirmations sont soutenues. Cette limite est traitée séparément par l’évaluation de génération et la revue humaine.

## 11. Dense et Sparse Retrieval

Le modèle dense `all-MiniLM-L6-v2` produit des vecteurs normalisés de dimension 384, avec révision épinglée et limite de 256 tokens. Le contrat enregistre également les versions des bibliothèques d’inférence. Un changement de contrat invalide le snapshot.

BM25 utilise FastEmbed `Qdrant/bm25` et une empreinte d’artefact. L’index sparse possède collection et alias distincts. Les publications réconcilient les 32 passages actifs et vérifient les données avant bascule d’alias. Les anciennes collections sont conservées pour audit.

## 12. Hybrid Retrieval et RRF

Les résultats dense et sparse sont fusionnés par Reciprocal Rank Fusion : chaque résultat reçoit la somme des termes `1 / (c + rang)` des listes où il apparaît, avec `c=60` dans la configuration de démonstration. Cette fusion compare les rangs sans additionner des scores de natures différentes.

Le service refuse des snapshots appartenant à des corpus logiques différents. Les traces conservent rangs, scores et provenance. Aucun résultat scientifique ne permet encore de quantifier le gain de BM25 ou RRF sur le jeu R09.

## 13. CrossEncoder et Query Rewriting

Le CrossEncoder `cross-encoder/ms-marco-MiniLM-L6-v2`, révision `233902d25c440f23af6f7d6e94d2946bac0bee0a`, relit les couples question/passage. Il utilise le CPU et une limite de 512 tokens ; les scores sont des logits non calibrés, pas des probabilités. La configuration habituelle prévoit 20 candidats puis cinq passages, avec moins de candidats si les filtres réduisent le corpus.

La réécriture LangChain/Groq est une extraction conservative optionnelle, limitée à un appel, qui conserve question, nombres et conditions. Le scénario réel a renvoyé une question inchangée : aucune amélioration n’est démontrée. Le dense, le BM25 configuré en anglais et le CrossEncoder anglophone ont des limites FR/EN à mesurer ; aucune supériorité multilingue n’est revendiquée.

## 14. Text-to-SQL et sécurité

SQLGlot parse une seule requête analytique, vérifie tables, colonnes, fonctions et scopes et rejette les constructions hors du sous-ensemble autorisé. Les protections SQLite indépendantes comprennent URI lecture seule, `query_only`, extensions désactivées, authorizer, limite de lignes, budget d’instructions VM et timeout.

La génération produit un SQLDraft structuré. Une seule réparation est permise pour une erreur récupérable ; un rejet de sécurité ou de ressources ne peut pas être contourné par réparation. Le résultat contient SQL, paramètres, colonnes, lignes, unités, statut de troncature et identifiant de base. L’identifiant courant est une empreinte de métadonnées de fichier ; la vérification d’immuabilité de livraison utilise séparément un hash complet.

## 15. MCP

Le SDK officiel implémente un serveur et un client stdio réels : initialisation, `list_tools`, `call_tool`, validation des arguments/résultats et fermeture. Les trois seuls outils autorisés sont `explain_schema`, `run_sql` et `search_policies`. Le chemin du sous-processus est fixe ; aucun shell arbitraire n’est exposé.

Un test de protocole lance effectivement le serveur. La vérification sur données réelles découvre neuf tables, compte 99 441 commandes et récupère trois passages dans chacun des quatre modes. La clé Groq est absente de l’environnement enfant. Stdout est réservé au protocole, stderr aux diagnostics.

## 16. LangChain et LangGraph

LangChain fournit les prompts, ChatGroq et sorties structurées. LangGraph compile un StateGraph typé avec classification, planification, exécution des outils, vérification et synthèse, des conditions de route et des reducers pour les événements.

L’historique est limité à huit messages ; la récursion et les outils sont bornés. La route hybride inclut la preuve SQL dans le même fournisseur de génération documentaire et conserve la validation canonique des citations. Une réponse distingue clarification, insuffisance de contexte et erreur technique. Le mode sans API annonce explicitement son routage déterministe et ses réponses extractives.

## 17. Interface Web

Les cinq pages sont AI Assistant, Business Analytics, Document Explorer, Agent Monitoring et Evaluation Dashboard. Les analyses utilisent le même client MCP que l’agent. Plotly trace les agrégats réels ; les filtres ne promettent que les analyses effectivement prises en charge.

Le monitoring montre route, méthode, outils, latence, statut et erreurs, sans raisonnement privé. Le dashboard n’affiche que les exports réels complets marqués comme mesurés ; il affiche « Non évalué » en leur absence. Les cinq pages passent Streamlit AppTest sur une base de test ; le serveur réellement démarré répond HTTP 200. La vérification visuelle manuelle reste à faire car le navigateur automatisé est bloqué par l’environnement.

## 18. Méthodologie expérimentale

R09 propose 50 questions, 63 qrels et 50 réponses : 30 questions développement et 20 test, 25 FR et 25 EN, dont six sans réponse. Toutes sont encore en attente de revue. Vingt cas supplémentaires couvrent SQL, hybride et hors périmètre ; ils restent aussi candidats. Le total est 70 questions candidates, inférieur à l’objectif indicatif d’environ 100, sans ajout artificiel.

Le retrieval compare Dense, BM25, Hybrid, Hybrid_reranked et Hybrid_reranked_with_rewriting avec Recall/Precision/MRR/MAP/nDCG aux cutoffs et latences. La génération compare LLM sans RAG, Dense, Hybrid et Hybrid_reranked. Elle sépare EM/F1/ROUGE-L, similarité sémantique, jugement factuel, validité et support des citations. L’agent mesure routage, confusion, exécution SQL, outils, abstention et sécurité.

Le développement sert au choix des paramètres ; le test exige une configuration gelée issue du développement. Les exports incluent Git, empreintes des sources/annotations, versions, paramètres et erreurs. Les résultats lexicaux ne sont pas des preuves de justesse. Le juge automatique conserve ses affirmations et doit être confronté à des évaluateurs humains, avec accord brut et kappa de Cohen sur des décisions comparables.

## 19. Résultats réellement obtenus

| Vérification | Observation | Portée |
|---|---|---|
| Suite hors ligne complète | 378 tests en 45,88 s au contrôle principal | Tests fonctionnels, fixtures et protocole réel ; pas un score métier |
| Qualité de livraison | Ruff, pip check, diff check valides | Environnement Windows local |
| Données | 99 441 commandes ; six analyses concordantes CSV/SQL | Base locale réelle, inchangée |
| Documents | Huit documents, 32 passages | Corpus synthétique actif |
| MCP réel | Neuf tables ; quatre modes retournant chacun trois passages | Stdio officiel, Qdrant local persistant |
| Modèles | Dense, BM25 et CrossEncoder exécutés | Disponibilité d’inférence, pas mesure de pertinence |
| Groq réel | DOCUMENTARY, ANALYTICS et HYBRID ont répondu dans les scénarios finaux | Démonstrations ponctuelles |
| Hybride final | Une ligne SQL : 7 827 commandes livrées après la date estimée ; une citation canonique | Définition de la requête, pas efficacité de politiques |
| Interface | Serveur HTTP 200 ; cinq pages AppTest | Pas de capture ou validation visuelle native |
| Benchmark scientifique | Non exécuté | Annotations humaines non validées |

Le budget de 20 appels Groq autorisés est entièrement consommé, échecs compris. Les premières tentatives sont conservées dans les diagnostics locaux ; les succès finaux ne constituent pas un taux de réussite global. Les preuves expurgées sont dans [FINAL_VALIDATION.json](evidence/FINAL_VALIDATION.json).

## 20. Analyse des erreurs

Les premiers appels structurés ont échoué avec HTTP 400 lorsque les budgets de sortie étaient trop faibles. Les limites de tokens et l’effort de raisonnement ont été adaptés puis retestés dans le même budget autorisé.

La normalisation SQLGlot de `strftime` introduisait un nœud de conversion non autorisé. Une autorisation précise de ce nœud et un test de régression ont corrigé le cas sans élargir à des fonctions arbitraires. Une question hybride était classée analytique ; une garde conservative exige désormais la combinaison explicite des preuves. La synthèse hybride reçoit maintenant le résultat SQL vérifié.

Un démarrage Windows impliquant SciPy/OpenBLAS bloquait la recherche dans le sous-processus MCP. Le préchargement sur le thread principal et la limitation des threads BLAS ont permis la vérification réelle des quatre modes. Ces corrections ne prouvent pas une robustesse générale à tous les environnements.

## 21. Limites

Docker/Qdrant Server n’a pas pu être validé ; le backend local persistant n’a pas les garanties opérationnelles d’un serveur concurrent. La revue humaine, les comparaisons scientifiques et l’accord humain/juge manquent. Les données Olist sont historiques et les documents sont fictifs.

Les encodeurs anglophones limitent potentiellement les questions françaises. Le mode sans API couvre un catalogue borné, pas tout SQL exprimable en langage naturel. Les autorisations SQL sont volontairement restrictives. Les tests d’injection et de sécurité documentent des cas, pas une garantie absolue. Les captures d’écran et la validation visuelle n’ont pas été inventées.

## 22. Perspectives

Les prochaines actions nécessaires sont la revue indépendante par les deux membres du groupe, la correction des annotations, le gel du développement puis les trois campagnes d’évaluation avec un nouveau budget API explicite. Les graphiques doivent être produits uniquement depuis ces résultats.

Une validation Qdrant Server, un essai comparatif multilingue et une revue visuelle de la soutenance compléteraient la portée technique. Aucun fine-tuning n’est nécessaire pour la livraison actuelle et aucune mise en production n’est revendiquée.

## 23. Conclusion

L’application et ses outils sont livrés avec des validations locales et des scénarios réels traçables. Les protections SQL, le transport MCP officiel et l’orchestration LangGraph permettent d’examiner la provenance des réponses. La clôture scientifique reste ouverte jusqu’à la validation humaine des références et à l’exécution des benchmarks ; aucun meilleur système ni gain de qualité n’est annoncé à ce stade.

Références consultées : [cours AI Engineering](https://github.com/Nadjib23/AI-Engineering-Course), [supports de cours Drive](https://drive.google.com/drive/folders/1Hb_-1wqsOvQuyvwo8oR1-hsf7CkrYqa_), [SDK MCP Python](https://github.com/modelcontextprotocol/python-sdk), [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api). Les deux dépôts GitHub de projet fournis n’étaient pas lisibles depuis l’accès web utilisé ; aucune implémentation distante n’a été copiée et le workspace est resté la source de vérité.
