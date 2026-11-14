# Architecture initiale

## Objectif et périmètre

Répondre avec des preuves aux questions SQL, documentaires et mixtes. Ce document
décrit la cible. La configuration et le pipeline CSV→SQLite avec analyses fixes
en lecture seule sont implémentés en phases 1–2. Les sous-jalons 3A–3B ajoutent les
sources, l'extraction MD/TXT/PDF, les chunks LangChain et le registre de versions ;
l'index vectoriel et la génération restent à développer.

```mermaid
flowchart TD
    U[Utilisateur] --> UI[Streamlit]
    UI --> A[Agent LangChain]
    A <--> L[Groq via langchain-groq]
    A --> C[Client MCP]
    C --> S[Serveur MCP SDK officiel - stdio local]
    S --> SQL[run_sql]
    S --> RAG[search_policies]
    S --> SC[explain_schema]
    SQL --> DB[(SQLite en lecture seule)]
    SC --> DB
    RAG --> Q[(Qdrant dense et BM25)]
    RAG --> RE[CrossEncoder]
    CSV[CSV Olist immuables] --> V[Validation et import]
    V --> DB
    DOC[PDF TXT Markdown synthétiques] --> I[Extraction, versions et chunks]
    I --> E[Sentence Transformers et FastEmbed BM25]
    E --> Q
```

## Contrats prévus

| Module futur | Responsabilité | Preuve attendue |
|---|---|---|
| data / sql | Validation CSV, import relationnel et requêtes sécurisées | SQL, paramètres, colonnes, lignes, limite et origine |
| ingestion | Extraction, hash, versions, remplacement et provenance | Document, page/section, chunk, version et hash |
| embeddings / retrieval | Dense, sparse, hybride et reranking | Passages, identifiants, méthode et scores interprétables |
| mcp_server / mcp_client | Découverte et invocation réelle des trois outils | Tests client/serveur du protocole |
| agents / rag | Routage, preuves et synthèse Pydantic | Réponse, citations, incertitude et refus motivé |
| evaluation | Références, métriques et expériences | Prédictions, erreurs, configuration, latence et rapports |
| app | Chat, documents, analytics et benchmarks Streamlit | Interface reliée aux services testés |

Ces modules seront ajoutés lorsqu'ils auront du code réel. Le package installé
évite les imports ambigus depuis des dossiers `src` disparates.

La couche actuelle `data/` comporte `schema.py` (tables, types, clés et relations),
`pipeline.py` (validation, import et qualité) et `analytics.py` (requêtes fixes et
calculs indépendants sur CSV). La base finale n'est publiée qu'après les contrôles
d'intégrité. Les sorties existantes ne sont pas remplacées. Le
[schéma détaillé](DATA_SCHEMA.md) décrit les transformations et périmètres métier.

La couche documentaire `ingestion/policies.py` valide le catalogue et utilise
`extraction.py` pour MD/TXT/PDF. `chunking.py` découpe avec LangChain, en gardant
sections/pages, lignes et offsets exacts. `registry.py` synchronise transactionnellement
le catalogue complet dans une base SQLite distincte d'Olist : révisions historiques,
chunks et pointeurs actifs. Un fichier inchangé est réutilisé, une source modifiée
exige une nouvelle version, et les anciens passages restent archivés.
Les vecteurs devront être réconciliés avec la liste complète des chunks actifs lors
de l'étape Qdrant. Le registre local n'effectue aucune écriture vectorielle.
Voir [la démarche RAG](RAG_WALKTHROUGH.md).

## Choix de simplicité

SQLite suffit au MVP local. Qdrant tourne dans Docker ; Python, Streamlit et le
serveur MCP tournent dans le venv Windows. Le transport MCP stdio évite un serveur
HTTP supplémentaire. LangGraph reste optionnel si la gestion d'état le justifie.
FastEmbed produira les vecteurs sparse `Qdrant/bm25` ; Qdrant assurera leur stockage
et la recherche sparse/hybride. Sentence Transformers reste le moteur dense.

## Sécurité et justesse à implémenter

Le futur SQL cumulera validation syntaxique et sémantique sur le schéma autorisé,
connexion SQLite `mode=ro`, authorizer, limite de résultats et interruption des
requêtes longues. Les documents et résultats des outils sont des données non
fiables, jamais des instructions. Les réponses mixtes devront obtenir les deux
types de preuves avant synthèse et signaler le scénario fictif.

Chaque chunk conservera document_id, nom, type, source, page ou section, chunk_id,
catégorie, version, langue, date d'ingestion et hash. Les mises à jour devront
retirer les versions obsolètes sans casser les références d'évaluation.

L'évaluation comprendra au moins 50 questions revues et annotées, Recall@1/3/5,
MRR, Precision@k, justesse SQL, fidélité, citations, abstention et latence. Aucun
résultat ne sera annoncé avant exécution ; les questions d'évaluation resteront
séparées des documents indexés et prompts d'exemples.
