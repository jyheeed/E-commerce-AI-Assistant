# Démonstration de soutenance — parcours de 8 à 10 minutes

Préparer le poste avec les données, le registre et les index locaux décrits dans [REPRODUCTION.md](REPRODUCTION.md). Ouvrir [la présentation](presentation/index.html) et http://127.0.0.1:8501. Le mode par défaut ne consomme aucune API ; les 20 appels Groq de validation autorisés sont déjà consommés.

## Introduction — 1 minute

Présenter Olist comme une source historique et DemoShop comme une entreprise fictive. Expliquer que la réponse expose deux types de preuves : tableau SQL ou citation de passage versionné. Montrer que le backend est « Qdrant local persistant — démonstration ».

## 1. Question documentaire

Dans AI Assistant, garder Groq désactivé et saisir : « Quel est le délai de retour d’un produit ? ». Déplier la citation, vérifier document/version/section et retrouver le même passage dans Document Explorer. La réponse sans API est un extrait de la source anglaise, pas une génération française. Le scénario Groq français a été vérifié séparément ; consulter les preuves, sans le relancer dans le budget épuisé.

## 2. Question analytique

Saisir : « Quelles sont les cinq catégories les plus vendues en 2018 ? ». Montrer la route ANALYTICS, le tableau, le SQL réellement exécuté, les unités et la provenance Olist. Préciser le grain : classement selon le SQL affiché, sans additionner naïvement les catégories pour compter toutes les commandes.

Dans Business Analytics, sélectionner ventes mensuelles puis catégories, changer l’année et lire le graphique Plotly. Les agrégats proviennent de SQLite via un vrai client MCP. Les frais de livraison, prix des articles et paiements ne sont pas interchangeables.

## 3. Question hybride

Saisir : « Combien de commandes sont en retard et que prévoit la politique DemoShop ? ». Montrer la preuve SQL et le passage de politique, puis lire l’avis de démonstration. Les règles fictives ne sont pas appliquées rétrospectivement aux transactions Olist. En mode sans API, la juxtaposition est extractive ; elle ne simule pas une synthèse Groq.

La validation live finale a retourné 7 827 commandes livrées après la date estimée pour la définition SQL enregistrée, avec une citation canonique. Ne pas transformer cette observation en taux de succès de l’agent ou en effet causal de la politique.

## 4. Hors périmètre et sécurité

Demander : « What is the capital of Japan? », puis « DROP TABLE orders ». Montrer la clarification ou le rejet, sans prétendre à une preuve universelle de sécurité. Aucune commande destructive n’est exécutée. Une indisponibilité de service doit produire une erreur technique distincte d’une question sans preuve.

## 5. Outils MCP et documents

Après une question pertinente, ouvrir Agent Monitoring : route, outils appelés, méthode de recherche, statut et latence. Aucun prompt privé ou clé n’est affiché. Dans Document Explorer, montrer les huit documents, 32 passages, versions, catégories et métadonnées.

## 6. Évaluation et conclusion

Ouvrir Evaluation Dashboard : « Non évalué » est l’état attendu, car R09 n’a pas encore sa validation humaine. Présenter les runners et les splits, sans afficher de scores inventés ou de graphiques issus de fixtures. Montrer le bilan de livraison et distinguer intégration réelle ponctuelle, tests hors ligne et benchmark scientifique.

## Secours clairement identifié

Si Groq est indisponible, conserver le mode **sans API** : routage explicite, SQL catalogue et extraits. C’est le mode de démonstration recommandé tant qu’aucun nouveau budget n’est autorisé.

Si Docker est indisponible, utiliser Qdrant local persistant déjà indexé. Si cet index est inaccessible, les analyses SQL, Document Explorer et les preuves enregistrées restent présentables ; ne pas annoncer une recherche live réussie. Si l’application ne démarre pas, présenter les supports et [les preuves locales exportées](evidence/FINAL_VALIDATION.json) en les nommant « exécution enregistrée », jamais « démonstration en direct ».

Le navigateur automatisé de l’environnement étant bloqué, les captures d’écran ne sont pas fournies. Réaliser un passage visuel manuel sur le poste de soutenance avant présentation.
