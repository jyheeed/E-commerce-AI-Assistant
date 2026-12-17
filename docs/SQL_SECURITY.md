# R06 — SQL sécurisé et Text-to-SQL

Le schéma métier dérive des neuf tables de data/schema.py. Le catalogue décrit
le grain, les clés, les centavos BRL et le risque de multiplication des montants
entre lignes d'articles et paiements. Marchandises, fret et paiements restent distincts.

SecureSQLService impose SQLGlot SQLite, une instruction SELECT/UNION, résolution
des colonnes et scopes, allowlist des tables/fonctions, refus des sources externes,
CTE récursives, jointures sans ON, fonctions d'extension et instructions d'écriture.
Les nœuds normalisés de strftime sont permis après vérification de leur traduction SQLite.

Défenses indépendantes : URI mode=ro, PRAGMA query_only, extensions désactivées,
authorizer SQLite, fetch borné avec indication de troncature, limites de longueur/
profondeur/colonnes/variables, progress handler monotone et budget VM. La connexion
est toujours fermée. Le plafond applicatif est 100 lignes par défaut ; timeout 5 s.

GroqSQLProvider réutilise LangChain/Groq et un schéma structuré strict. Une seule
réparation d'erreur d'exécution récupérable est permise ; les refus de sécurité
et dépassements de ressources ne déclenchent pas de réparation contournant le validateur.
En mode sans API, un catalogue de requêtes explicites remplace honnêtement la génération.

Preuves : 25 tests SQL (six références, attaques, authorizer indépendant, limites,
immutabilité et dates). La base Olist réelle est interrogée par le même service via
MCP ; aucun chemin de base ou shell n'est accepté dans les arguments d'outil.
Les résultats contiennent SQL exécuté, paramètres, colonnes, lignes, unités,
troncature et identité de base. database_id est une empreinte du nom/taille/mtime,
pas une prétendue preuve de justesse sémantique du texte de la réponse.
