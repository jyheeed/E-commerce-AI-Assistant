# Résultats observés sur les fichiers Olist

Mesures locales du 13 novembre 2026, produites par `scripts/prepare_olist.py` et
`scripts/validate_olist_analytics.py`. Elles concernent les fichiers présents dans
ce workspace, identifiés par leurs SHA-256 dans le rapport local, et ne sont pas
des résultats de benchmark de l'assistant.

## Volumes et doublons

| Table | Lignes importées | Lignes supplémentaires identiques après conversion |
|---|---:|---:|
| customers | 99 441 | 0 |
| orders | 99 441 | 0 |
| order_items | 112 650 | 0 |
| order_payments | 103 886 | 0 |
| products | 32 951 | 0 |
| sellers | 3 095 | 0 |
| order_reviews | 99 224 | 0 |
| category_translation | 71 | 0 |
| geolocation | 1 000 163 | 261 831 |

Les 261 831 répétitions géographiques sont conservées. On observe également
981 148 lignes au-delà de la première par préfixe postal, qu'elles soient identiques
ou différentes. Le préfixe postal n'est donc pas une clé unique.

Le nombre de répétitions de `review_id` au-delà de sa première occurrence est 814,
alors qu'aucune ligne d'avis complète n'est identique après conversion.

## Valeurs manquantes

| Table | Colonne | Champs vides |
|---|---|---:|
| products | product_category_name | 610 |
| products | product_name_lenght | 610 |
| products | product_description_lenght | 610 |
| products | product_photos_qty | 610 |
| products | product_weight_g | 2 |
| products | product_length_cm | 2 |
| products | product_height_cm | 2 |
| products | product_width_cm | 2 |
| orders | order_approved_at | 160 |
| orders | order_delivered_carrier_date | 1 783 |
| orders | order_delivered_customer_date | 2 965 |
| order_reviews | review_comment_title | 87 656 |
| order_reviews | review_comment_message | 58 247 |

Les autres colonnes source n'ont pas de champ vide au sens exact `""` du lecteur
CSV ; ce constat ne constitue pas une validation sémantique de toutes leurs valeurs.

## Relations et contrôles

- `foreign_key_check` : aucune violation des six relations imposées.
- `integrity_check` : `ok`.
- 13 produits avec une catégorie renseignée mais sans traduction.
- 775 commandes sans article ; 1 sans paiement ; 768 sans avis.
- 8 commandes au statut `delivered` sans timestamp de livraison client.
- Aucune livraison client datée avant l'achat parmi les dates renseignées.
- Aucun prix, frais de livraison ou montant de paiement négatif.
- Aucun score d'avis vide ou hors de l'intervalle 1–5.

Les absences de lignes enfants ne sont pas supprimées ou automatiquement qualifiées
d'erreurs : elles restent disponibles pour des analyses par statut et cas métier.

## Calculs SQL vérifiés contre les CSV

Les six groupes de résultats concordent intégralement avec les calculs indépendants.

| Indicateur | Résultat observé | Périmètre |
|---|---:|---|
| Commandes en 2016 | 329 | Tous statuts |
| Commandes en 2017 | 45 101 | Tous statuts |
| Commandes en 2018 | 54 011 | Tous statuts |
| Somme des prix des articles | 13 591 643,70 BRL | Tous les articles importés, hors frais |
| Somme des frais de livraison des articles | 2 251 909,54 BRL | Tous les articles importés |
| Catégorie avec le plus d'articles | cama_mesa_banho : 11 115 | Tous statuts, classement par nombre d'articles |
| Commandes éligibles au calcul du délai | 96 470 | Livrées, trois dates requises présentes |
| Délai moyen achat→livraison | 12,558217 jours | Même sous-ensemble |
| Livraisons après le timestamp estimé | 7 826 | Même sous-ensemble ; comparaison exacte des heures |

Les montants stockés et comparés sont en centavos entiers ; les valeurs BRL ci-dessus
ne sont qu'une présentation. Les résultats complets par statut et moyen de paiement,
le top 10, le SQL exécuté et les références CSV sont dans
`data/processed/olist/analytics_validation.json`.

Les empreintes des neuf sources sont enregistrées dans
`data/processed/olist/quality_report.json`. Elles ont été contrôlées de nouveau
avant et après la validation ; le fichier SQLite n'a pas changé pendant les requêtes.
Pour reproduire les mesures et les règles de préparation, voir [DATA_SCHEMA.md](DATA_SCHEMA.md).
