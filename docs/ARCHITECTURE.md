# Architecture initiale

## Objectif et périmètre

Répondre avec des preuves aux questions SQL, documentaires et mixtes. Ce document
décrit la cible. La configuration et le pipeline CSV→SQLite avec analyses fixes
en lecture seule sont implémentés en phases 1–2. Les sous-jalons 3A–3B ajoutent les
sources, l'extraction MD/TXT/PDF, les chunks LangChain et le registre de versions.
Le sous-jalon 3C ajoute Sentence Transformers et la recherche dense Qdrant ;
le jalon 3D hors ligne
ajoute `rag/models.py` et `rag/answers.py` : représentation des réponses et validation
des citations, sans fournisseur LLM ni nouvel appel au vector store.
R04b ajoute ensuite l'adaptateur LangChain/Groq ; R05.1 le valide sur le scénario
réel de retour. L'orchestration agent/MCP reste à développer.
La phase 3 est clôturée ; 214 tests passent après ajout de la présentation FR/EN.
Les conceptions suivantes sont dans [PHASE4_PLAN.md](PHASE4_PLAN.md) et
[AGENT_DESIGN.md](AGENT_DESIGN.md), sans implémentation majeure nouvelle.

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
`embeddings/dense.py` fournit un encodeur local lazy, avec révision fixée et refus
de troncature silencieuse. `retrieval/dense.py` construit un snapshot Qdrant des
passages actifs, vérifie ses payloads et publie un alias atomique. La recherche
contrôle la cohérence avec le registre avant/après sa requête et renvoie les preuves
et citations. Les anciens snapshots restent archivés ; le registre d'ingestion
n'écrit pas directement dans Qdrant. Voir [le guide dense](DENSE_RETRIEVAL.md).
Voir [la démarche RAG](RAG_WALKTHROUGH.md).

La couche `rag/` transforme un brouillon `AnswerDraft` non fiable et les preuves
retrieval en `StructuredAnswer`. L'application fournit séparément l'ensemble
complet des chunks actifs et le contrat embeddings de confiance. L'assemblage
recalcule le snapshot, compare les hits aux sources autorisées, puis valide les
citations contre le seul sous-ensemble récupéré. Les références affichées sont
dérivées du chunk canonique. Les statuts réponse/abstention/erreur ont des invariants
distincts ; aucun appel LLM n'est effectué. Voir [les contrats](STRUCTURED_ANSWERS.md).

L'intégration R04b dans `rag/pipeline.py` réutilise ce validateur avant divulgation
des preuves, après génération et après relecture finale du registre. Elle applique
un budget de contexte en conservant les passages complets dans l'ordre. Un prompt
LangChain versionné (`rag/prompts.py`) alimente `GroqDraftProvider` (`rag/groq.py`),
qui utilise `ChatGroq.with_structured_output` avec JSON Schema strict. Le transport
R05.1 sélectionne seulement des `passage_id` stables. Leur résolution reprend
texte complet et métadonnées des seuls hits transmis, sans transcription d'extrait
par le modèle. Le `CitationReference` applicatif reste complet ; le `AnswerDraft`
est ensuite obligatoirement assemblé contre le snapshot indépendant ; aucune
citation invalide n'est supprimée pour sauver une réponse. Les erreurs techniques
restent des erreurs, avec catégories et compteurs d'usage autorisés. Les seuls
retries sont ceux du pipeline et sont bornés. Voir [GROQ_GENERATION.md](GROQ_GENERATION.md).

`rag/presentation.py` consomme uniquement un `StructuredAnswer` validé et produit
une vue localisée : avis synthétique d'après les métadonnées citées, corps inchangé,
références canoniques. Cette vue ne valide ni ne répare de source et ne modifie pas
le modèle de réponse. Le script publie `presentation` à côté de `answer` ; le
consommateur peut rendre `render_text()` pour inclure l'avis avant le texte.
Le prompt v3 précise langue/concision, avec préférence serveur auto/fr/en ; ses
tests sont offline et ne constituent pas un nouveau test réel de Groq.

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
