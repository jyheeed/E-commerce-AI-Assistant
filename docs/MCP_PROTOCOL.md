# R07 — SDK MCP officiel, serveur et client stdio

Lancer : .venv/Scripts/python.exe -m ecommerce_assistant.mcp_server.
Le client crée un véritable sous-processus, initialise ClientSession, découvre
exactement explain_schema/run_sql/search_policies, puis appelle call_tool.
Les arguments supplémentaires, outils inconnus et résultats incohérents sont refusés.
Timeout et context managers ferment session, flux et processus.

La clé Groq n'est jamais transmise au serveur. L'environnement enfant est allowlisté
et Settings(_env_file=None, groq_api_key=None) empêche la lecture indirecte de .env.
Les diagnostics et bibliothèques écrivent sur stderr ; stdout est réservé au protocole.
L'initialisation des DLL numériques sur le thread principal Windows et des threads
BLAS bornés corrigent un blocage d'import observé réellement, sans charger de modèle à l'import du package.

search_policies réutilise les services Dense/Sparse/Hybrid/reranking existants.
Aucune réécriture Groq n'est exécutée dans le serveur sans clé. Les snapshots,
UUID et citations canoniques sont transportés et revalidés par le parent.

Preuve locale réelle : verify_mcp.py a découvert neuf tables, compté 99 441 commandes,
vérifié l'absence de clé Groq enfant et obtenu trois passages dans chacun des
quatre modes. Backend : Qdrant local persistant, pas Qdrant Server.
Les collections et alias Dense/Sparse contiennent 32 passages chacun.

Commandes :
~~~powershell
& ./.venv/Scripts/python.exe scripts/prepare_demo_models.py --download-authorized
& ./.venv/Scripts/python.exe scripts/prepare_demo_index.py --confirm-indexing
& ./.venv/Scripts/python.exe scripts/verify_mcp.py --local-path data/processed/qdrant_demo --search
~~~
Les deux premières commandes sont à lancer uniquement avec l'autorisation
appropriée de téléchargement/indexation. Les collections précédentes sont conservées.
