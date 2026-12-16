# R09 — jeu d'évaluation retrieval (brouillon)

## Statut et sources

Ce jeu contient 50 questions candidates, leurs qrels clairsemés et des réponses
de référence proposées. **Aucune annotation n'a été validée par un membre du
groupe** : les questions, 63 qrels et 50 réponses portent
`PENDING_HUMAN_REVIEW`. Elles ne constituent pas encore une ground truth et ne
doivent pas être utilisées pour publier un score scientifique.

Les annotations sont ancrées exclusivement dans le manifeste et les documents
DemoShop présents sous `data/policies/`. Ces huit documents sont synthétiques,
en anglais et en version `1.0.0` ; ils ne décrivent pas les opérations réelles
d'Olist.

| Document | Version | Sections actives |
|---|---:|---|
| `policy-returns` | `1.0.0` | RET-01 à RET-04 |
| `policy-refunds` | `1.0.0` | REF-01 à REF-04 |
| `policy-shipping` | `1.0.0` | SHP-01 à SHP-04 |
| `policy-delivery` | `1.0.0` | DEL-01 à DEL-04 |
| `policy-cancellation` | `1.0.0` | CAN-01 à CAN-04 |
| `policy-payments` | `1.0.0` | PAY-01 à PAY-04 |
| `policy-support` | `1.0.0` | SUP-01 à SUP-04 |
| `policy-warranty` | `1.0.0` | WAR-01 à WAR-04 |

Le registre local lu en lecture seule contient 32 passages actifs : quatre par
document, un par section. Les 32 UUID de passages figurant dans les qrels ont été
résolus à partir de ce registre, avec leurs métadonnées document/version/section ;
les 32 passages sont couverts au moins une fois. Aucun UUID ni document source
n'a été créé ou modifié pour préparer le jeu. Le registre et les données Olist
restent des fichiers locaux ignorés par Git.

## Répartition candidate

| Axe | Répartition |
|---|---|
| Questions | 50 |
| Catégories | retours 7, remboursements 7, livraison 7, expédition 7, paiements 6, annulation 6, support 5, garantie 5 |
| Langue des questions | français 25, anglais 25 |
| Split | développement 30, test 20 |
| Qrels non nuls | 63 : grade 1 = 6, grade 2 = 11, grade 3 = 46 |
| Questions sans passage pertinent | 6 ; qrels et sources vides |
| Réponses candidates | 50 |
| Revue humaine en attente | 50 questions, 63 qrels et 50 réponses |

Les questions couvrent des faits directs, des formulations paraphrasées ou
lexicales, des conditions, des références à plusieurs sections, les deux langues
et des cas sans réponse documentaire. Chaque `intent_group` identifie une
intention; le validateur interdit qu'un groupe traverse développement et test.
Il détecte aussi les doublons textuels après normalisation, mais ne peut pas
prouver l'absence de paraphrases sémantiques : cette dernière vérification
appartient aux réviseurs.

## Conventions d'annotation

- `questions.json` contient l'identifiant, le texte, la langue, la catégorie,
  le type, le split, l'intention, la possibilité de répondre, les passages
  pertinents, les documents/versions sources et le statut de revue.
- `qrels.json` contient un jugement par paire question/passage, son niveau,
  l'UUID réel du passage, l'identité/version du document, la section et le statut
  de revue. Les paires omises ont le niveau **0 — non pertinent** ; aucun zéro
  n'est matérialisé. Les niveaux explicites sont 1 — partiellement pertinent,
  2 — pertinent, 3 — directement pertinent et essentiel.
- Pour une question sans réponse, `answerability` vaut `unanswerable`, les listes
  de passages et de sources sont vides et aucun qrel n'est créé. Les six cas
  portent sur des informations propres à une commande ou une transaction absente
  du corpus.
- `reference_answers.json` contient une proposition de réponse dans la langue
  de la question, les passages/documents qui l'étayent et le même statut de
  revue. Les traductions françaises sont à vérifier contre les sources anglaises.
- Les trois fichiers emploient le même `dataset_id`. Toute annotation reste
  `DRAFT` ou `PENDING_HUMAN_REVIEW` jusqu'à une vérification réelle. Après revue,
  le statut `HUMAN_VALIDATED` peut être employé.
- Vérifier séparément la naturalité de la question, sa réponseabilité, la fidélité
  de la réponse, les qrels et leurs niveaux, les citations, la langue, la catégorie
  et l'absence de fuite entre splits. Ne pas transformer une suggestion de modèle
  en jugement humain.

## Validation et métriques

Le validateur compare les IDs des qrels aux passages actifs en lecture seule et
vérifie les versions, empreintes source, sections, catégories documentaires,
références, doublons, niveaux et groupes de split :

```powershell
& .\.venv\Scripts\python.exe -m ecommerce_assistant.evaluation.dataset
& .\.venv\Scripts\python.exe -m pytest -q tests\test_evaluation_dataset.py
```

Le contrat `calculate_ranking_metrics` prépare Hit@K, Precision@K, Recall@K, F1@K, MRR, AP
par question et nDCG@K. `aggregate_ranking_metrics` calcule le macro-MAP en
moyennant l'Average Precision des questions answerable. Un passage est
binaire-pertinent si son grade est supérieur à zéro ; nDCG emploie le gain
`2^grade - 1`. Precision@K divise par K ; l'AP par question divise la somme des
précisions aux rangs pertinents par le nombre total de passages pertinents de la
question. Les questions sans qrel positif sont exclues des métriques de classement
et devront faire l'objet d'une mesure d'abstention distincte.

Aucun baseline Dense Retrieval n'a été exécuté : Docker/Qdrant est inaccessible
et aucune question de développement n'a encore reçu la validation humaine. Le
baseline ne pourra commencer qu'après validation du sous-ensemble de développement
et disponibilité du service. Le split test ne doit pas servir au réglage.

## Fiche de revue humaine

La fiche complète des 50 questions est disponible dans
[`review/R09_HUMAN_REVIEW.md`](review/R09_HUMAN_REVIEW.md). Elle contient les
réponses proposées, les textes exacts des passages actifs, leurs identifiants,
versions, citations canoniques, qrels et champs séparés pour les deux membres du
groupe. Le générateur valide les références avant écriture et refuse d'écraser une
fiche déjà annotée. Pour régénérer une fiche avant le début de la revue, employer
`--overwrite`; le script refuse de remplacer une fiche avec cases cochées ou
commentaires/corrections :

```powershell
& .\.venv\Scripts\python.exe scripts\render_r09_review.py --overwrite
```

Cette génération ne modifie aucun JSON et ne change aucun statut. Les questions,
qrels et réponses restent `PENDING_HUMAN_REVIEW`. Plusieurs champs français avaient
des `?` littéraux au milieu des mots. Les JSON sont valides en UTF-8, mais aucun
historique Git ni source textuelle originale ne permet de récupérer les caractères
remplacés. Les réponses ont été corrigées à partir des politiques DemoShop anglaises;
les reformulations des questions sont des propositions linguistiques à valider.
Le [relevé avant/après](review/R09_ENCODING_PROPOSALS.md) documente chaque champ.
Le validateur refuse désormais les marqueurs de remplacement `�` et les `?` au
milieu d'un mot.

Après validation du sous-ensemble development, les modes Dense, BM25 et Hybrid
peuvent être comparés sur les mêmes questions et aux cutoffs K=1, 3, 5 et 10 :

```powershell
& .\.venv\Scripts\python.exe scripts\evaluate_retrieval.py
```

Le runner ne prend que des questions dont la question, la réponse et tous les
qrels sont `HUMAN_VALIDATED`; il exclut le split test et garde séparés les cas
unanswerable. Il mesure le temps des appels de recherche, incluant le chargement
initial si c'est le premier appel. Aucun score n'est disponible actuellement :
toutes les annotations restent `PENDING_HUMAN_REVIEW`, et le serveur Qdrant réel
est indisponible.

## R11d — protocole finalisé

La CLI exige désormais toutes les annotations development validées avant toute
connexion. Cinq configurations, métriques par K, erreurs, abstention optionnelle,
exports et conventions sont décrits dans
[RETRIEVAL_BENCHMARK.md](../docs/RETRIEVAL_BENCHMARK.md). Les résultats de fixtures
ne sont pas des mesures scientifiques ; les 50/63/50 annotations réelles restent
en attente. Aucun fichier JSON d'annotation n'a été modifié pendant R11d.
