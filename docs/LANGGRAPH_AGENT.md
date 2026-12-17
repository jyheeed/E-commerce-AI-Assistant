# R08 — Orchestration et preuves

AgentRuntime compile un StateGraph typé : classify → plan → tools → verify →
synthesize → END. Des conditional edges terminent les demandes hors périmètre.
Les événements techniques sont accumulés par reducer, sans raisonnement privé.

Routes : DOCUMENTARY, ANALYTICS, HYBRID, OUT_OF_SCOPE. La classification structurée
LangChain/Groq est complétée par des garde-fous déterministes : une demande explicite
de deux sources conserve les deux branches, et les écritures dangereuses sont refusées.
L'historique est limité à huit messages et 1 000 caractères par message.

La planification SQL découvre le schéma via MCP. Toute exécution SQL ou recherche
passe réellement par le client MCP ; aucune simulation Python n'est présentée comme
le protocole. Au maximum une réparation SQL, aucune boucle non bornée et recursion_limit=10.
Les refus techniques restent des erreurs, pas des abstentions normales.

Les preuves SQL et documentaires sont séparées. La synthèse documentaire réutilise
generate_answer/assemble_answer. En hybride, un adaptateur ajoute le résultat SQL
vérifié au contexte du fournisseur existant ; le tableau reste affiché séparément.
Un avis calculé par le code distingue Olist historique et DemoShop fictif.

Sans API : routage et SQL catalogue explicites, réponse extractive du passage
canonique ; ce mode de secours est indiqué. Il n'est pas présenté comme inférence Groq.

Validations réelles autorisées : documentaire answered avec citation, analytique
answered avec cinq lignes pour les catégories 2018, hybride answered avec SQL et
citation, hors périmètre clarification, écriture dangereuse refusée. La réécriture
réelle a répondu unchanged ; aucune amélioration de pertinence n'est déduite.
Budget de validation : 20 appels Groq consommés sur 20, y compris les sondes en
échec corrigées. Aucun autre appel n'est lancé sans nouvelle autorisation.
