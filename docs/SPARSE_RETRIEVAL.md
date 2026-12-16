# R11a — Sparse BM25

## Statut et versions

Le service BM25 est implémenté pour les tests hors ligne. FastEmbed `0.9.1`
fournit `SparseTextEmbedding("Qdrant/bm25")`, les méthodes séparées `embed` et
`query_embed`, et indique que ce modèle nécessite le modificateur IDF.
`qdrant-client==1.15.1` expose `SparseVectorParams(modifier=Modifier.IDF)`,
`SparseVector` et `query_points` avec le paramètre `using`. Le serveur configuré
est `qdrant/qdrant:v1.15.5`.

Le contrat client a été testé avec Qdrant en mémoire. **Le serveur Docker réel
n'était pas accessible pendant R11a** : aucune compatibilité d'intégration réelle,
indexation serveur ou mesure de latence n'est revendiquée.

## Architecture

- `FastEmbedSparseEmbedder` charge FastEmbed uniquement lors d'un encodage, pointe
  vers `Settings.model_cache/fastembed` et fonctionne en mode local-only par défaut.
  Le modèle `Qdrant/bm25` est léger et algorithmique ; le snapshot inclut l'identifiant,
  les versions FastEmbed/mmh3/stemmer, les paramètres BM25 et le SHA-256 des fichiers
  du modèle résolu.
- Les vecteurs sparse sont normalisés : indices uniques, triés et représentables en
  uint32 ; poids positifs, finis et représentables en float32. Les requêtes utilisent
  explicitement `query_embed`, pas l'encodeur de passages.
- Qdrant stocke un vecteur sparse nommé `bm25` avec `Modifier.IDF`. Les poids BM25
  calculés par FastEmbed et le score retourné par Qdrant sont des scores de classement,
  **pas des probabilités ni des similarités cosinus**.
- L'index sparse possède son propre alias (`<QDRANT_COLLECTION>_sparse`) et une
  collection immuable par fingerprint. Il lit le même registre actif, conserve les
  UUID, textes et métadonnées existants, valide le payload et le hash du vecteur
  stocké, puis bascule l'alias atomiquement. Les collections précédentes ne sont pas
  supprimées. L'alias et la collection dense ne sont ni modifiés ni migrés.
- Les filtres category/document/version réutilisent le même contrat que Dense
  Retrieval. Les citations sont générées avec `citation_for`; chaque résultat expose
  l'UUID, le texte, le score, le rang, la source/version, section ou page, la méthode,
  le snapshot et la citation canonique.
- L'analyseur est fixé à `english`, comme les huit documents DemoShop actifs. Il
  est identique pour les documents et les requêtes ; les questions françaises ne
  bénéficient donc pas d'une traduction ni d'une recherche cross-linguale implicite.

## Installation et exécution

Installation ciblée, sans mise à jour globale des dépendances :

```powershell
& .\.venv\Scripts\python.exe -m pip install -e ".[sparse]"
```

Cette opération installe FastEmbed `0.9.1` et ses dépendances déclarées. Dans
l'environnement testé, `huggingface-hub` a été résolu vers `1.33.0` car FastEmbed
requiert `<2`; `pip check` ne signale pas de conflit. Aucun fichier de modèle n'a
été téléchargé pendant l'installation.

Les tests d'encodeur et d'index n'exigent ni modèle téléchargé ni serveur Docker :

```powershell
& .\.venv\Scripts\python.exe -m pytest -q tests\test_sparse_embeddings.py tests\test_sparse_retrieval.py
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
```

Après validation humaine de R09 et disponibilité de Qdrant, l'indexation réelle
doit être explicitement confirmée. Ajouter `--download-model` seulement si les
fichiers BM25 ne sont pas déjà dans le cache :

```powershell
& .\.venv\Scripts\python.exe scripts\index_sparse_policies.py --confirm-real-indexing
& .\.venv\Scripts\python.exe scripts\index_sparse_policies.py --confirm-real-indexing --download-model
& .\.venv\Scripts\python.exe scripts\search_sparse_policies.py "What is the return period?" --category returns --k 5
```

`--confirm-real-indexing` est requis par le script pour toute écriture serveur.
`--download-model` est un consentement distinct au téléchargement des fichiers
FastEmbed. La commande de recherche n'indexe rien et reste local-only pour le modèle.

## Couverture de validation

| Niveau | Résultat R11a |
|---|---|
| Tests unitaires / encodeur factice | Vecteurs, dimensions sparse, entrées vides, chargement lazy, cache, version et fichiers modèle |
| Tests avec mocks | Dépendance ou modèle absent, téléchargements non implicites, erreur de connexion propagée |
| Qdrant en mémoire | IDF, publication d'alias, points et métadonnées, recherche top-k/filtrée, snapshots incomplets/obsolètes, intégrité, conservation du dense et des anciennes collections |
| Serveur Qdrant réel | **UNVERIFIED** : Docker et `127.0.0.1:6333` inaccessibles ; aucune collection réelle touchée |

R09 reste `PENDING_HUMAN_REVIEW`. Aucun baseline Dense/BM25 ni score Hit@K,
Precision@K, Recall@K, MRR ou nDCG n'est publié. La comparaison est bloquée jusqu'à
la validation humaine d'un sous-ensemble development et la disponibilité du serveur ;
le split test ne doit pas servir au réglage.

Références : [FastEmbed 0.9.1](https://github.com/qdrant/fastembed/tree/v0.9.1),
[vecteurs Qdrant](https://qdrant.tech/documentation/manage-data/vectors/).
