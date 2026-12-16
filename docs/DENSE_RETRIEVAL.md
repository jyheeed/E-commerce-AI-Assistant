# Étape 3C — Comprendre la recherche dense

## Des textes aux preuves retrouvées

Un embedding représente un texte par une liste de nombres. Nous encodons chaque
passage et la question avec le même modèle, puis Qdrant compare leurs vecteurs.
Le modèle est préentraîné : aucun entraînement ou fine-tuning n'a lieu ici.

```mermaid
flowchart LR
    R[Passages actifs du registre] --> E[Sentence Transformers CPU]
    E --> Q[Qdrant : vecteurs, texte et métadonnées]
    U[Question] --> EQ[Même modèle]
    EQ --> S[Similarité cosinus et filtres]
    Q --> S
    S --> P[Passages, scores et citations]
```

Le résultat est une liste de preuves, pas encore une réponse rédigée. Le score
cosinus n'est pas une probabilité de justesse. Une question sans réponse peut
aussi avoir des voisins ; l'abstention sera traitée et évaluée avec la génération.

## Configuration réellement testée

| Élément | Valeur |
|---|---|
| Modèle | sentence-transformers/all-MiniLM-L6-v2 |
| Révision fixée | 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 |
| Vecteurs | 384 dimensions, normalisés |
| Limite | 256 tokens par texte, troncature silencieuse refusée |
| Inference | Sentence Transformers 5.7.0, Torch 2.15.0+cpu, Transformers 5.23.0, Tokenizers 0.23.3 |
| Stockage | Client Qdrant 1.15.1, serveur Docker 1.15.5 |
| Cache | .cache/models/, exclu de Git |

Les paramètres sont configurables dans `.env`. Changer de modèle exige d'ajuster
ensemble nom, révision, dimension et limite de tokens. La dimension réelle est
vérifiée. Si un passage dépasse la limite, réduire `CHUNK_SIZE` et réingérer.
Les poids ne sont chargés qu'au premier encodage et sont réutilisés dans l'instance.
La recherche utilise le cache local ; seul `--download-model` autorise un téléchargement.

La fiche du modèle indique l'anglais. Nos premiers exemples sont en anglais ; la
qualité des questions françaises reste à évaluer. Sources primaires :
[fiche du modèle](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) et
[API SentenceTransformer](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html).

## Installation et commandes Windows

Depuis la racine, après la préparation du registre 3B :

```powershell
& .\.venv\Scripts\python.exe -m pip install 'torch==2.15.0+cpu' --index-url https://download.pytorch.org/whl/cpu
& .\.venv\Scripts\python.exe -m pip install -e '.[dev,documents,retrieval]'
docker compose up -d qdrant
Invoke-RestMethod http://localhost:6333/healthz
& .\.venv\Scripts\python.exe scripts/index_policies.py --download-model
```

Ce modèle public ne requiert ni clé Groq ni compte Hugging Face. L'avertissement
sur les symlinks Windows n'a pas empêché le chargement et n'a pas nécessité de
changement des droits administrateur pour le modèle.

Le relevé `requirements-phase3c.lock.txt` enregistre les versions Windows/Python 3.12.
Pour le réinstaller, installer d'abord PyTorch CPU comme ci-dessus, puis utiliser
`pip install -r requirements-phase3c.lock.txt` et `pip install --no-deps -e .`.
Ce relevé inclut des dépendances Windows et n'est pas un lock multiplateforme.

Pour les tests hors ligne sans Torch ni modèle, `requirements.txt` suffit :
il ajoute le client Qdrant aux extras dev et documents. Les tests utilisent le vrai
client en mémoire et des embeddings factices, sans appel réseau ni conteneur.

Après le premier téléchargement :

```powershell
& .\.venv\Scripts\python.exe scripts/index_policies.py
& .\.venv\Scripts\python.exe scripts/search_policies.py 'How long do I have to request a return?' --k 3
& .\.venv\Scripts\python.exe scripts/search_policies.py 'When is a refund initiated?' --category refunds --k 3
```

Filtres disponibles : catégorie, identifiant de document et version. Une version
archivée ne redevient pas active parce qu'un filtre la mentionne. Après modification
des sources, réingérer puis réindexer avant les recherches.

## Synchronisation et provenance

Le contenu exact, ses métadonnées et la configuration d'embeddings définissent
une empreinte de snapshot. Une collection physique porte cette empreinte ; un alias
stable `synthetic_policies` pointe vers le snapshot publié.

L'indexeur lit tout l'ensemble actif, calcule les embeddings manquants, remplit la
collection, vérifie ses IDs/payloads et son schéma, puis relit le registre avant de
basculer l'alias en une opération Qdrant. Une synchronisation identique ne réencode
rien. Un snapshot partiel jamais publié peut être complété ; un snapshot actif
altéré est refusé. Un alias ou une collection manifestement étranger n'est pas écrasé.

Les recherches contrôlent la cohérence registre/alias avant et après la requête.
Chaque passage retourné doit correspondre au texte et aux métadonnées du registre
actif. Un changement détecté impose une nouvelle synchronisation. Les citations
incluent version, section ou page, lignes et identifiant du chunk.

Il n'y a pas de transaction distribuée SQLite/Qdrant ni de verrou multi-indexeurs :
exécuter une synchronisation à la fois dans ce prototype local. Les contrôles
détectent les changements du registre pendant une opération.

Les anciens snapshots sont conservés pour l'audit mais ne sont plus recherchés par
l'alias actif. Aucun nettoyage destructif de collections n'est automatique. La
réconciliation utilise tous les IDs actifs, pas le delta éphémère de 3B, pour être
reprenable après échec. Voir [les alias Qdrant](https://qdrant.tech/documentation/manage-data/collections/).

## Observations du 14 novembre 2026

Le serveur Docker répond au contrôle de santé. La première synchronisation a
indexé **32 passages en 384 dimensions** ; la seconde indique `embedded_chunks=0`
et `alias_switched=false`.

```powershell
& .\.venv\Scripts\python.exe scripts/verify_dense_retrieval.py --output data/processed/policies/dense-smoke-v1.json
```

Le fichier existe déjà : utiliser un nouveau nom pour refaire la démonstration.
Il conserve questions, textes retrouvés, scores, citations, modèle, révision,
version serveur et durées. La première durée inclut le chargement du modèle.

| Exemple anglais | Section attendue | Sections réellement retrouvées dans l'ordre |
|---|---|---|
| Délai de demande de retour | RET-01 | RET-01, SUP-01, RET-03 |
| Initiation d'un remboursement approuvé | REF-03 | CAN-02, REF-03, RET-01 |
| Prix standard sous 300 BRL | SHP-03 | SHP-03, REF-02, DEL-03 |

Les sections attendues figurent parmi les trois premières ; REF-03 est deuxième
pour la question sur le remboursement. Ces exemples choisis à la main vérifient
le chemin fonctionnel, sans constituer le benchmark de 50+ questions. Aucun Recall
ou MRR global n'en est déduit. Les tests avec embeddings factices vérifient le
logiciel, pas la qualité linguistique.

La prochaine étape 3D ajoutera la synthèse structurée/citée avec Groq via LangChain.
BM25, hybride et reranking restent en phase 4 ; MCP et l'agent viendront ensuite.

## Audit de cohérence du 19 novembre 2026

La recherche vérifie maintenant l'ensemble des IDs et payloads du snapshot avant
et après la requête, même pour les passages exclus par les filtres. Un passage
manquant, étranger ou altéré provoque un refus ; aucune réparation destructive
n'est automatique. Les quatre nouveaux cas de régression ont échoué avant la
correction, puis la suite complète a réussi : **90 tests en 9,21 s**.

Les vérifications parcourent deux fois les payloads : coût O(N) acceptable pour
les 32 passages actuels, à mesurer sur un corpus plus grand. Elles ne vérifient
pas les coordonnées de chaque vecteur et ne remplacent pas une transaction
distribuée. Les collections publiées restent réservées à un seul indexeur.

Le moteur Docker Desktop est aujourd'hui inaccessible et `/healthz` ne répond
pas localement. Les mesures du 14 novembre ci-dessus restent des preuves
historiques ; cette correction est validée avec Qdrant en mémoire et encodeur
factice, sans réexécution du modèle ou du serveur réels. Voir
[l'audit complet](PROJECT_AUDIT.md).

## R10 — Versionner les bibliothèques d'inférence (15 décembre 2026)

`EmbeddingSpec` enregistre aussi les versions de Transformers et Tokenizers ;
comme les versions Sentence Transformers et Torch, elles font partie de
`snapshot_fingerprint`. L'owner passe à `ecommerce-assistant/dense-v2`, ce qui
empêche une empreinte calculée sous le contrat précédent d'être réutilisée.
Les modifications n'altèrent pas les collections : une synchronisation future
construira un nouveau snapshot, basculera l'alias après vérification et gardera
l'ancienne collection.

La compatibilité de migration a été vérifiée avec Qdrant en mémoire, incluant la
conservation d'un alias/collection dense historique et l'invalidation après une
mise à jour de Tokenizers. Le serveur réel n'était pas disponible le 15 décembre ;
aucune migration d'index réel n'a donc été exécutée. Les dépendances/transitives
exactes du venv sont dans `requirements-phase3c.lock.txt`. FastEmbed, le schéma
sparse et la recherche hybride restent hors de ce jalon.
