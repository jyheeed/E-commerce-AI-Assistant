# Comprendre la construction du RAG

État actuel : **3A, 3B et 3C réalisés**. Les documents sont chargés, découpés, suivis
dans un registre et recherchables dans Qdrant. Les réponses Groq (3D) restent à
développer. Le récit de 3A ci-dessous explique les fondations initiales.

## Pourquoi une seconde source ?

SQLite répond aux questions chiffrées sur les transactions Olist. Les documents
répondent aux questions sur les règles de la boutique. Le RAG, ou « génération
augmentée par récupération », cherchera les bons passages avant de demander au
modèle de rédiger une réponse appuyée sur ces preuves.

```mermaid
flowchart LR
    D[Documents de référence] --> C[Découpage en passages]
    C --> E[Embeddings : représentation numérique]
    E --> Q[Stockage dans Qdrant]
    U[Question] --> R[Recherche des passages pertinents]
    Q --> R
    R --> G[Groq via LangChain : rédaction avec preuves]
    G --> A[Réponse avec citations]
```

Ce schéma est la cible. **3A** a réalisé les sources et la lecture Markdown ;
**3B** ajoute PDF/TXT, chunks et historique ; **3C** ajoute embeddings et index.
La génération de réponse n'est pas encore implémentée.

## Les sources créées

Les huit documents concernent une boutique fictive, **DemoShop**. Ils sont en
anglais et leur langue déclarée est `en` ; les explications du projet restent en
français. La qualité de la recherche et des réponses aux questions françaises
devra être évaluée ultérieurement, sans présumer un support multilingue déjà validé.

| Document | Identifiant | Sections stables |
|---|---|---|
| [Retours](../data/policies/returns.md) | policy-returns | RET-01 à RET-04 |
| [Remboursements](../data/policies/refunds.md) | policy-refunds | REF-01 à REF-04 |
| [Expédition](../data/policies/shipping.md) | policy-shipping | SHP-01 à SHP-04 |
| [Livraison](../data/policies/delivery.md) | policy-delivery | DEL-01 à DEL-04 |
| [Annulation](../data/policies/cancellation.md) | policy-cancellation | CAN-01 à CAN-04 |
| [Paiements](../data/policies/payments.md) | policy-payments | PAY-01 à PAY-04 |
| [Support](../data/policies/support.md) | policy-support | SUP-01 à SUP-04 |
| [Garantie](../data/policies/warranty.md) | policy-warranty | WAR-01 à WAR-04 |

Chaque texte déclare son caractère synthétique. Ce ne sont pas des politiques
officielles d'Olist. Leur date d'effet fictive est le 14 novembre 2026 : elles ne
s'appliquent pas rétrospectivement aux transactions Olist. Toute comparaison entre
les deux sources restera une simulation explicitement identifiée.

Le [catalogue manifest.json](../data/policies/manifest.json) décrit les sources
actives : identifiant, titre, fichier, catégorie, version, langue et date d'effet.
La version `1.0.0` est déclarée. Depuis 3B, un registre local conserve l'historique
et désigne la version active ; le remplacement des vecteurs viendra avec Qdrant.

Au chargement, le programme calcule un SHA-256 des octets et relève les sections
avec leurs lignes de début/fin. Il harmonise les fins de ligne Windows/Linux en
mémoire sans réécrire les fichiers. Le hash reste celui des octets originaux.
Un document Markdown est localisé par section et lignes, sans page inventée.
Ces sections sont des unités de source, pas encore des chunks RAG. `loaded_at`
désigne la date UTC de lecture, pas une ingestion dans Qdrant.

## Comprendre une future réponse

Question : « Combien de temps ai-je pour demander un retour ? »

La règle `RET-01` indique 14 jours calendaires après livraison, avec livraison
comptée comme jour zéro. Plus tard, le système devra retrouver ce passage et citer
« Return Policy, version 1.0.0, section RET-01 ». Ceci est un exemple manuel du
résultat attendu, pas une réponse déjà générée par notre système.

Pour le remboursement, il faudra aussi lire `REF-01` et `REF-03` : inspection,
initiation du remboursement et délai bancaire sont des étapes distinctes. Répondre
« tout est remboursé en cinq jours » mélangerait ces étapes.

Les textes indiquent aussi leurs limites : pas de coût fixe d'étiquette de retour,
de stock en temps réel ou de délai de réparation précis. L'assistant devra dire
qu'une information manque, plutôt que d'inventer un montant ou une promesse.

Une question mixte demandera d'autres précautions : le délai moyen Olist
achat→livraison en jours calendaires n'est pas directement comparable à un délai
DemoShop après expédition en jours ouvrés. Il faudra harmoniser les indicateurs.

## Vérification locale

`ingestion/policies.py` valide le catalogue Pydantic, les chemins, les titres,
la mention synthétique et les sections non vides. Il refuse les identifiants
ambigus, les doublons exacts d'octets et les renvois entre sections non résolus.
Un fichier Markdown, TXT ou PDF absent du catalogue est signalé, plutôt qu'ignoré.
Depuis 3B, les fichiers déclarés peuvent être Markdown, TXT ou PDF avec texte extractible.
Les contrôles techniques ne prouvent pas la cohérence métier de tous les textes :
leur relecture humaine reste nécessaire.

```powershell
& .\.venv\Scripts\python.exe scripts/validate_policies.py
& .\.venv\Scripts\python.exe -m pytest -q
```

Un relevé local a été enregistré sous
`data/processed/policies/source-validation-v1.json`. Pour enregistrer un nouveau
relevé, ajouter `--output` suivi d'un nouveau chemin : le script refuse d'écraser
un rapport existant. Le chargement seul n'écrit rien. Aucun appel Groq ou Qdrant,
aucun téléchargement et aucune installation supplémentaire ne sont nécessaires.

## Suite de la phase 3

| Sous-jalon | Notion à comprendre | Livrable |
|---|---|---|
| 3A — Sources | Pourquoi les preuves précèdent le modèle | Corpus et lecture Markdown vérifiés |
| 3B — Ingestion | Extraction PDF/TXT, découpage LangChain et provenance | Chunks traçables ; doublons et versions persistés |
| 3C — Indexation | Embeddings et recherche vectorielle | Qdrant opérationnel et recherche dense |
| 3D — Réponses | Recherche de preuves puis synthèse Groq | Réponses citées et abstention sans preuve |

## Étape 3B — Des passages traçables et un historique

Le module `extraction.py` lit le texte UTF-8 des TXT/Markdown et utilise pypdf pour
les PDF. Un PDF conserve ses numéros physiques de pages, y compris lorsqu'une page
vide est présente. Les PDF entièrement sans texte ou chiffrés sont refusés ; il
n'y a pas d'OCR. Les lignes d'un PDF sont celles du texte extrait, pas des coordonnées
graphiques sur sa page. Les TXT/PDF doivent aussi annoncer leur caractère synthétique
et porter le titre déclaré. Seul le Markdown utilise nos identifiants de sections.

`chunking.py` applique le `RecursiveCharacterTextSplitter` de LangChain à chaque
section Markdown ou à chaque page PDF séparément. Un TXT est une unité textuelle
sans numéro de page. La taille maximale par défaut est **1 000 caractères**, avec
un chevauchement cible de **150 caractères**. Le chevauchement n'est pas garanti à
chaque frontière, ni entre sections/pages. Les petits passages restent entiers.

Sur nos huit documents, les sections sont plus courtes que la limite : le premier
relevé produit **32 passages**, un par section. Des tests avec des textes longs et
des tailles réduites vérifient aussi le découpage en plusieurs passages.

Chaque chunk possède un UUID stable et les métadonnées de sa source. Ses positions
`start_char` et `end_char` désignent l'intervalle `[début, fin[` dans sa section ou
dans le texte de sa page, et non dans un assemblage de tous les documents.
Nous vérifions que cet intervalle restitue exactement le passage. Les numéros de
lignes commencent à 1 ; un TXT/Markdown ne reçoit aucun numéro de page artificiel.
Le hash et les positions permettent de rattacher la citation à une version précise.

Le registre `data/processed/policies/registry.sqlite3`, distinct de la base Olist,
contient trois tables : historique `revisions`, passages `chunks` et pointeurs
`active_documents`. Chaque ingestion est une transaction sur le **catalogue actif
complet**. Un échec sur un document annule les changements des autres documents.

| Situation | Comportement |
|---|---|
| Même source, métadonnées et découpage | Réutilisation des chunks et de leur date d'ingestion |
| Texte ou métadonnées modifiés, même version | Refus : il faut incrémenter la version |
| Nouvelle version supérieure | Archivage de l'ancienne révision et activation de la nouvelle |
| Version inférieure à l'historique | Refus de retour silencieux à une ancienne version |
| Nouveau découpage, source inchangée | Nouvelle révision technique sans changer la version de la politique |
| Document retiré du catalogue complet | Désactivation ; historique conservé |
| Même fichier sous un nouvel identifiant | Refus du doublon exact détecté dans l'historique |

Ne retirez pas simplement une ligne du catalogue pour traiter un sous-ensemble :
le catalogue désigne la totalité des documents actifs. Pour archiver une source,
déplacez aussi son fichier hors de la racine des sources actives pour éviter le
contrôle des documents non catalogués. Une nouvelle version doit augmenter le
numéro `major.minor.patch` et préserver `document_id`.

Les identifiants incluent la source, sa version, son hash, l'emplacement et la
configuration, avec les versions de pypdf et du splitter. Une modification de
configuration ou de bibliothèque entraîne donc un nouveau découpage traçable.
`ingestion_date` est persistée à la création d'une révision ; réingérer le même
corpus ne la remplace pas.

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe scripts/ingest_policies.py
# Une seconde exécution doit indiquer unchanged pour les huit documents.
& .\.venv\Scripts\python.exe scripts/ingest_policies.py
```

`POLICIES_REGISTRY` permet de changer le chemin du registre. `CHUNK_SIZE` et
`CHUNK_OVERLAP` règlent les tailles ; `CHUNK_SEPARATORS` accepte un tableau JSON
de séparateurs dont le dernier doit être la chaîne vide, pour garantir une limite
de taille même sans espace dans le texte.

Le script affiche un passage réel et ses métadonnées pour faciliter la lecture.
Le registre conserve les anciens chunks pour l'audit ; `read_active_chunks` ne
retourne que ceux actifs. La liste `retired_chunk_ids` décrit les passages désactivés
pendant cette transaction locale. Elle ne constitue pas un journal durable de
synchronisation vectorielle et ne prouve aucune suppression dans Qdrant. En 3C,
il faudra réconcilier le contenu Qdrant avec l'ensemble complet des IDs actifs,
afin de pouvoir reprendre après une erreur ou une ingestion hors connexion.

## Étape 3C — Recherche dense vérifiée

Ce mécanisme est désormais implémenté sous forme de snapshots Qdrant et d'un alias
actif. Le modèle local transforme les passages et la question en vecteurs de 384
dimensions. La recherche renvoie les passages similaires avec leurs preuves, sans
encore synthétiser de réponse. Voir [DENSE_RETRIEVAL.md](DENSE_RETRIEVAL.md) pour les
commandes, les contrôles de versions et les résultats réellement observés.

BM25, recherche hybride et reranking restent en phase 4. Le protocole MCP et le
routage SQL/RAG/mixte viendront ensuite. Chaque maillon sera testé séparément.

## Étape 3D — Contrat de réponse et citations hors ligne

La couche `rag/` est implémentée et testée : un brouillon `AnswerDraft` contient
un texte et des claims de citations, jamais des preuves faisant autorité.
`assemble_answer` les compare aux passages réellement récupérés, au registre
actif complet fourni par l'application et au contrat embeddings attendu.
La réponse structurée conserve la provenance existante et calcule ses références
d'affichage à partir des chunks canoniques. Les références inconnues, versions,
pages, extraits et snapshots incohérents sont refusés ; les doublons valides sont
normalisés. Sans preuve suffisante, le brouillon peut déclarer une abstention.

Les 47 nouveaux tests sont entièrement hors ligne. Il ne s'agit pas encore d'une
génération : l'intégration LangChain/Groq reste le prochain jalon. Une citation
valide techniquement ne prouve pas la fidélité sémantique du texte. Voir les
[contrats, exemples et limites](STRUCTURED_ANSWERS.md).

## R04b — Adaptateur LangChain/Groq

Le pipeline peut maintenant demander un brouillon à un fournisseur injectable.
Il réutilise la recherche dense et ses filtres, valide les preuves avant envoi,
limite le contexte sans tronquer les passages, puis utilise un prompt LangChain
et un JSON Schema strict Groq. Le schéma de transport exige toutes les métadonnées
de citation, même les localisations nulles ; sa conversion en `AnswerDraft` est
suivie obligatoirement de `assemble_answer`.

Une citation inventée rejette la réponse entière ; une erreur réseau/quota reste
distincte d'un manque de preuves. Seuls réseau, timeout, 429 et 5xx sont retentés,
dans un budget de 1 à 3 tentatives, sans retries SDK supplémentaires. Le registre
complet est revérifié après génération pour détecter une mutation concurrente.

Les tests font fonctionner ChatGroq et son parseur sur un HTTP simulé, avec
Qdrant en mémoire pour les parcours intégrés. Aucun test ne constitue un appel
Groq réel. Le précontrôle réel a constaté l'absence de clé : **UNVERIFIED**.
Voir [la configuration, le prompt et la procédure R05](GROQ_GENERATION.md).

## R05.1 — Pourquoi sélectionner un passage plutôt que retaper sa citation

Un appel Groq réel a produit des identifiants et métadonnées corrects mais un
extrait dont les espaces/retours à la ligne différaient de la source. Le contrôle
exact l'a justement rejeté. Le diagnostic est désormais précis et optionnel ;
aucune normalisation tolérante du validateur n'a été ajoutée.

Le transport v2 fait sélectionner l'UUID d'un passage complet. L'application
résout cet UUID uniquement dans les preuves transmises et reprend le texte
canonique inchangé avant `assemble_answer`. Les références inconnues ou hors
contexte restent interdites ; un snapshot modifié reste rejeté. Le retest réel
répond 14 jours calendaires et cite RET-01 v1.0.0. Les limites linguistiques et de
faithfulness sont conservées dans [le rapport](R05_VALIDATION.md).

## Clôture — présentation et suite

Les critères convenus de phase 3 sont satisfaits et la clôture est documentée dans
[PHASE3_CLOSURE.md](PHASE3_CLOSURE.md), avec matrice académique et limites.
La vue de présentation affiche un avis de démonstration issu des métadonnées
canoniques, sans dépendre d'une phrase écrite par le LLM. Le prompt v3 précise
langue et concision ; ses tests sont hors ligne, sans nouveau résultat réel prétendu.

La phase 4 reste celle du retrieval avancé, conformément au choix utilisateur.
Le prochain incrément recommandé est R10 (contrats d'inférence/snapshot), puis
préparation R09 et BM25 R11a. La conception des outils SQL, du vrai MCP et du
graphe est préparée en phase 5, pas implémentée pendant cette mission.
