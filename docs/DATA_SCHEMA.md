# Données Olist : schéma et préparation

## Sources et reproduction

Source : [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
L'utilisateur a téléchargé les CSV ; le pipeline n'effectue aucun téléchargement.
Extraire les neuf fichiers directement dans `data/raw/olist/`, puis exécuter depuis
la racine, après installation du socle :

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_olist.py
& .\.venv\Scripts\python.exe scripts/validate_olist_analytics.py
& .\.venv\Scripts\python.exe -m pytest -q
```

Les sorties sont `data/processed/olist/olist.sqlite3`, `quality_report.json` et
`analytics_validation.json`. Elles sont locales et exclues de Git.
Les scripts refusent de remplacer une sortie existante. Pour une nouvelle version :

```powershell
& .\.venv\Scripts\python.exe scripts/prepare_olist.py --output-dir data/processed/olist-v2
& .\.venv\Scripts\python.exe scripts/validate_olist_analytics.py --run-dir data/processed/olist-v2
```

Une erreur conserve éventuellement `olist.building.sqlite3` dans le dossier du run,
mais aucune base finale n'est publiée pour cet import. Corriger la cause et utiliser
un nouveau dossier ; aucun nettoyage destructif n'est automatique. Si un run devient
la base utilisée par l'assistant, adapter `SQLITE_PATH` dans le `.env` local.

## Schéma relationnel

| Table | Fichier CSV | Clé primaire | Granularité |
|---|---|---|---|
| customers | olist_customers_dataset.csv | customer_id | Identifiant client associé aux commandes ; customer_unique_id identifie les acheteurs récurrents |
| orders | olist_orders_dataset.csv | order_id | Une commande |
| order_items | olist_order_items_dataset.csv | order_id, order_item_id | Un article d'une commande |
| order_payments | olist_order_payments_dataset.csv | order_id, payment_sequential | Un enregistrement de paiement |
| products | olist_products_dataset.csv | product_id | Un produit |
| sellers | olist_sellers_dataset.csv | seller_id | Un vendeur |
| order_reviews | olist_order_reviews_dataset.csv | source_row_number ajoutée | Un avis source ; review_id n'est pas unique dans les fichiers observés |
| category_translation | product_category_name_translation.csv | product_category_name | Une traduction de catégorie |
| geolocation | olist_geolocation_dataset.csv | source_row_number ajoutée | Une observation géographique, pas une ligne unique par préfixe postal |

```mermaid
erDiagram
    customers ||--o{ orders : customer_id
    orders ||--o{ order_items : order_id
    orders ||--o{ order_payments : order_id
    orders ||--o{ order_reviews : order_id
    products ||--o{ order_items : product_id
    sellers ||--o{ order_items : seller_id
```

Ces six relations sont imposées par SQLite, avec `foreign_keys=ON` lors de l'import.
Les clés primaires et colonnes de relations sont obligatoires. Les doublons de clé,
références orphelines et clés vides font échouer l'import.

La catégorie de `products` est liée logiquement à `category_translation`, sans
contrainte FK : 13 produits ont une catégorie non traduite. Une jointure externe
conserve ces produits ; la traduction manquante reste NULL. Il ne faut pas imposer
de FK vers `geolocation`, car le préfixe n'est pas unique et sa couverture n'est pas
garantie. Préagréger cette table avant toute jointure géographique.

## Colonnes et types

Le manifeste exécutable complet est [schema.py](../src/ecommerce_assistant/data/schema.py).
Le rapport local contient aussi le résultat de `PRAGMA table_info` pour chaque table.

- Identifiants, codes postaux, catégories, villes, états et commentaires : `TEXT`.
- Colonnes de dates (`*_timestamp`, dates de livraison, `shipping_limit_date`) :
  `TEXT` ISO `YYYY-MM-DD HH:MM:SS`, validé comme date réelle. Aucun fuseau n'est
  inventé ; les valeurs sont utilisées comme dates locales naïves du dataset.
- `order_item_id`, séquence et nombre de versements, score des avis, dimensions,
  poids et compteurs des produits : `INTEGER`, avec vérification du caractère entier.
- Latitude et longitude : `REAL`, valeurs non finies refusées.
- `price`, `freight_value`, `payment_value` : texte original conservé ; colonnes
  supplémentaires `price_cents`, `freight_value_cents`, `payment_value_cents` en
  `INTEGER` calculées par `Decimal`, sans arrondi. La précision supérieure au centavo
  est refusée. Un centavo vaut 0,01 BRL.
- `source_row_number` : numéro de l'enregistrement CSV logique, en comptant l'en-tête
  comme 1. Il ne désigne pas une ligne physique lorsqu'un avis contient des retours
  à la ligne. Les champs CSV multilignes sont lus avec le module `csv`.

Les noms source `product_name_lenght` et `product_description_lenght` sont conservés
tels quels pour éviter une transformation implicite du schéma.

## Règles de préparation

1. Le brut n'est jamais réécrit ; son SHA-256 est enregistré et contrôlé avant/après
   import, puis avant/après validation analytique.
2. Un champ CSV vide devient `NULL`. Aucun texte non vide n'est corrigé ou tronqué.
   Les valeurs manquantes ne sont ni imputées ni supprimées.
3. Les en-têtes, l'ordre des colonnes et la largeur des enregistrements sont vérifiés.
   Les fichiers absents, tables vides et valeurs typées invalides sont refusés.
4. Aucune ligne n'est dédupliquée. Le rapport mesure les lignes supplémentaires
   identiques après conversion des types, hors clé technique `source_row_number`.
5. Les répétitions d'identifiants d'avis et de préfixes postaux sont rapportées
   séparément des doublons de lignes complètes.
6. Les dates de livraison absentes restent NULL, y compris pour une commande livrée.
   Les calculs de délais explicitent le sous-ensemble de commandes éligibles.
7. `PRAGMA foreign_key_check` et `integrity_check` sont exécutés avant publication.

L'import est transactionnel pour les données. Un run contient une base, un rapport
de qualité et les empreintes des sources. Les versions Python/SQLite et la date UTC
du run y sont enregistrées. Les index couvrent les clés de jointure, la date d'achat
et la catégorie produit. Aucun package supplémentaire n'est nécessaire en phase 2.

## Définitions des six analyses de référence

| Analyse | Définition |
|---|---|
| orders_by_year | Nombre de commandes par année d'achat, tous statuts |
| orders_by_status | Nombre de commandes par statut source |
| item_totals | Nombre de lignes articles, somme des prix et des frais de livraison, tous statuts |
| payments_by_type | Nombre d'enregistrements et somme des montants enregistrés par moyen de paiement |
| top_categories | Dix catégories avec le plus d'articles ; égalités départagées par nom portugais ; tous statuts |
| delivery_summary | Commandes livrées avec achat, livraison réelle et estimation renseignés ; délai moyen achat→livraison et nombre livré après l'estimation |

Les prix des articles ne constituent pas automatiquement un revenu net ou un chiffre
d'affaires comptable. Les montants de paiement n'attestent pas à eux seuls un encaissement
définitif ; aucune comptabilité des remboursements n'est disponible ici. Chaque somme
reste attachée à sa définition et à son périmètre.

Le retard compare les timestamps exacts : une livraison plus tard dans la journée
que l'estimation à minuit est comptée après l'estimation. Ce choix est explicite ;
une comparaison par jour civil serait un indicateur distinct à définir.

Ne jamais joindre directement articles et paiements avant de sommer : une commande
avec deux articles et deux paiements produirait quatre lignes. Les requêtes de
référence agrègent ces sources séparément.

Les requêtes SQL fixes de [analytics.py](../src/ecommerce_assistant/data/analytics.py)
sont exécutées sur une connexion `mode=ro` et `query_only`. Un second calcul lit
directement les CSV et utilise `Decimal` et `datetime`, sans réutiliser les conversions
de l'importeur. Toutes les lignes et colonnes des résultats sont comparées ; seule
la durée moyenne tolère un écart de `1e-7` jour lié à l'arithmétique de `julianday`.
Cette validation ne remplace pas la revue métier ni les tests d'autres futures requêtes.

La validation de SQL libre généré par LLM, l'authorizer et les limites d'exécution
seront ajoutés avec l'outil MCP de phase 5. Aucun SQL arbitraire n'est exposé ici.
