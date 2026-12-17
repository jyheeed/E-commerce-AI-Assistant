> **État courant — 17 décembre 2026 :** la mission finale a autorisé et livré SQL sécurisé, MCP stdio réel, LangGraph et Streamlit. 378 tests passent ; les modèles et le backend Qdrant local persistant sont vérifiés en réel, Qdrant Server ne l’est pas. Les benchmarks restent ouverts faute de revue humaine et de nouveau budget API (20/20 consommés). Voir [le bilan de livraison](FINAL_DELIVERY.md) et [le guide](REPRODUCTION.md). Le texte antérieur ci-dessous constitue l’historique des décisions et du plan.

# Conception SQL, MCP et agent — phase 5

Ce document répond aux objectifs d'agent demandés lors de la clôture. L'utilisateur
a confirmé le maintien de la numérotation : **phase 4 retrieval, phase 5 agent**.
Il s'agit d'une conception, sans serveur, graphe, dépendance ou outil nouveau
implémenté. Les noms R06/R07/R08 de ROADMAP sont conservés.

## Architecture proposée

```mermaid
flowchart TD
    U[Question et contexte conversationnel borné] --> ROUTE[Routeur LangGraph typé]
    ROUTE -->|documentaire| P[Plan search_policies]
    ROUTE -->|analytique| S[Plan explain_schema et run_sql]
    ROUTE -->|mixte| B[Plan SQL et politiques de démonstration]
    ROUTE -->|hors périmètre ou ambigu| REF[Abstention ou clarification]
    P --> C[Client MCP réel]
    S --> C
    B --> C
    C --> M[Serveur SDK officiel MCP stdio]
    M --> SQL[Service SQL contraint]
    M --> SC[Schéma autorisé]
    M --> RAG[Retrieval existant]
    SQL --> DB[(SQLite Olist en lecture seule)]
    RAG --> Q[(Qdrant et registre documentaire)]
    C --> CHECK[Vérification des preuves et budget]
    CHECK --> SYN[Synthèse LangChain/Groq]
    SYN --> VAL[Validation de réponse et provenance]
    VAL --> VIEW[Présentation et sources distinctes]
```

Le client doit réellement découvrir et appeler les outils MCP ; appeler directement
une fonction Python dans un test ne prouve pas ce protocole. Le backend Qdrant,
le registre et la génération restent les services existants. Streamlit vient
ensuite comme consommateur, pas comme lieu d'implémentation de logique métier.

## A. Service SQL R06

Réutiliser `data/schema.py`, la base Olist et `REFERENCE_QUERIES` dans
`data/analytics.py`. Les six analyses couvrent commandes par année/statut,
totaux des articles, paiements par type, catégories et livraison. Les classements
clients, revenus mensuels et produits spécifiques sont des besoins futurs, pas
des fonctions déjà validées par la seule présence de SQLite.

Définir les mots métier avant calcul : somme de marchandises, encaissements et
frais de livraison ne sont pas interchangeables avec un chiffre d'affaires
comptable. Conserver centavos entiers BRL, périmètre de statuts et dates explicites.
Éviter la multiplication des montants en joignant plusieurs tables 1–N ; valider
les nouveaux agrégats sur des fixtures et des calculs indépendants.

Service proposé `data/sql.py` :

- Chemin de base fixé par configuration serveur ; aucun chemin ou fichier fourni
  par le LLM. Connexion existante uniquement, URI mode=ro et PRAGMA query_only.
- Parsing SQL dialecte SQLite, une instruction SELECT autorisée ; CTE/UNION
  seulement dans un sous-ensemble explicitement testé. Chaque sous-requête et
  référence est validée ; une blacklist de mots n'est pas une protection suffisante.
- Allowlist de tables/colonnes et fonctions ; refuser schémas système, ATTACH,
  PRAGMA utilisateur, écritures, extensions et fonctions dangereuses, y compris
  leurs variantes en sous-requête ou table-valued function. Pas de Python arbitraire.
- Paramètres Pydantic scalaires, sans substitution de noms d'objet par interpolation.
  Authorizer SQLite indépendant du parseur et extensions désactivées.
- Plafond de lignes et lecture bornée, indication explicite de troncature ; budget
  de temps monotone et pas VM via progress handler. Les grandes allocations de
  fonctions doivent aussi être bloquées : un LIMIT seul ne borne pas les ressources.
- Résultat typé : requête, paramètres autorisés, colonnes, lignes, troncature,
  unité et origine historique Olist, identité de base/configuration vérifiable.
  Les traces évitent secrets et contenu inutile des lignes individuelles.

Les requêtes fixes existantes ne deviennent pas un outil SQL libre par simple
remplacement de leur texte. R06 doit livrer les défenses avant exposition au LLM.

## B. Outils MCP R07

| Outil prévu | Arguments exposés | Résultat et limites |
|---|---|---|
| `explain_schema` | Sélection optionnelle parmi tables autorisées | Tables, colonnes, clés, unités et précautions de jointure ; pas de fichier arbitraire |
| `run_sql` | SQL dans le sous-ensemble validé, paramètres scalaires, limite bornée | Exécution par R06, résultat typé et traçable ; pas d'option désactivant la sécurité |
| `search_policies` | Question et filtres bornés existants | Passages, UUID, méthode/spec/snapshot et provenance ; pas de réponse LLM brute ni chemin libre |

Serveur `mcp_server.py` via SDK officiel, client `mcp_client.py` et démonstration
stdio à créer au jalon. stdout exclusivement protocole, diagnostics stderr ;
arguments, résultats et noms d'outil validés ; annulation/timeout et arrêt propre
du processus. Pas de shell construit à partir des arguments d'outil.

La clé Groq doit rester dans l'adaptateur de génération parent. Un environnement
enfant réduit ne suffit pas si `Settings()` relit `.env` : le serveur devra charger
explicitement sa seule configuration autorisée, sans relire la clé Groq depuis le
fichier local. Tester cette frontière, pas seulement vérifier que la clé est masquée
par repr. Les paramètres LLM ne peuvent modifier les URL, credentials ou chemins.

Tests requis : initialisation client/serveur, `list_tools`, appel réel des trois
outils, erreurs d'arguments/nom inconnu, timeout, stderr séparé, absence de secret
dans environnement/résultats et fermeture du sous-processus. Les fixtures SQL et
retrieval peuvent rester hors ligne ; le protocole, lui, doit être réellement exécuté.

## C. Graphe LangGraph R08

État proposé : question, route (`documentary`, `analytics`, `hybrid`, `out_of_scope`),
budget d'étapes/tentatives, plan typé, appels d'outils, preuves documentaires et SQL,
erreurs bornées et résultat final. Historique conversationnel limité et séparé des
instructions ; aucune clé dans l'état transmis au modèle.

Séquence : router -> planifier -> appeler MCP -> vérifier les preuves -> composer
-> valider -> terminer. Le routeur décide d'un mode parmi une enum ; le code mappe
vers les seuls outils exposés. Ne pas supposer qu'un modèle accepte simultanément
tool calling et JSON Schema strict : valider la capacité retenue au jalon, ou
séparer le routage structuré de l'invocation MCP contrôlée par l'application.

Budgets à fixer et tester avant exécution : appels d'outils totaux, délais et une
éventuelle réparation SQL explicitement bornée. Une erreur technique reste une
erreur ; une clarification ou abstention n'est justifiée que par ambiguïté,
absence de preuves ou hors périmètre. Un outil inconnu ne déclenche aucun fallback
exécutable. Aucun retry infini ni appel fournisseur supplémentaire implicite.

Pour documentaire, réutiliser `AnswerDraft` et `assemble_answer`. Pour analytique,
introduire une preuve SQL typée avant synthèse, sans forcer des tableaux dans une
fausse citation documentaire. Pour hybride, exiger les deux preuves et garder
leurs identités distinctes ; adapter un contrat agent unique au jalon, pas une
seconde validation documentaire concurrente.

## D. Séparation des sources et résultats mixtes

Olist est historique ; DemoShop est fictif, avec politiques datées de démonstration.
Une comparaison mixte doit être formulée comme **scénario de démonstration**, jamais
comme preuve que les vendeurs Olist étaient soumis à ces règles en 2016–2018.
Ne pas déduire une violation du droit des consommateurs d'un écart à DemoShop.
Les indicateurs d'origine sont calculés depuis les preuves, à l'image de la
présentation de phase 3, et non laissés à la seule discrétion du modèle.

## Plan incrémental de phase 5

| Sous-jalon | Fichiers prévus | Dépendances | Acceptation/tests | Risque et résultat démontrable |
|---|---|---|---|---|
| R06a — Analytics et schéma typés | `data/analytics.py`, schéma/contrats, tests | Données phase 2 | Six requêtes fixes accessibles via contrat, unités/jointures vérifiées ; pas de SQL libre | Confusion de métriques ; démontrer agrégats connus sans LLM |
| R06b — SQL contraint | Futur `data/sql.py`, extra SQL et tests adversariaux | R06a, choix parseur résolu | Toutes défenses SQL ci-dessus testées, rejets sans modification du fichier | Contournement AST/authorizer ou ressources ; requête sûre et attaque refusée |
| R07a — Serveur MCP | Futur serveur et contrats d'outils | R06b, retrieval stable | Trois outils, validation, stdout protocole, pas de secret Groq | Fausse conformité de décorateurs ; démarrer un vrai serveur |
| R07b — Client et intégration | Futur client, démo et tests sous-processus | R07a | initialize/list/call réels, erreurs/timeout et arrêt propre | Fuite d'environnement, processus orphelin ; démo des trois outils |
| R08a — Routage offline | Futurs `agents/state.py`, routeur/graphe et tests | R07b, dépendances LangGraph résolues | Quatre routes, faux LLM, budget de pas et outils contrôlés | Routes instables ; traces déterministes sans API |
| R08b — Synthèse avec preuves | Futurs services agent/synthèse, tests | R08a, contrats SQL/doc distincts | Erreurs/refus, hybridité explicitement fictive, citations/tableaux vérifiés | Texte non fidèle ; un parcours SQL/RAG/mixte avec preuves |
| R08c — Démo intégrée réelle | Script de démonstration, rapport local ignoré | R08b, budget API explicitement autorisé | Modèle/version, appels et limites réellement observés | Ne pas confondre mocks et E2E ; revue avant UI et benchmark |

Les fichiers sont des destinations de conception, pas des fichiers créés. Cette
phase ne débute pas avec un commit monolithique SQL + MCP + LangGraph.
