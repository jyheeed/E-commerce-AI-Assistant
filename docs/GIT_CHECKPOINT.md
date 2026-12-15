# Checkpoint Git proposé après clôture de phase 3

## Constat vérifié le 19 novembre 2026

- Branche `main`, HEAD `81e2564`, référence locale `origin/main` identique.
  Aucun fetch pendant la mission : état actuel du serveur distant UNVERIFIED.
- Distant configuré `https://github.com/jyheeed/E-commerce-AI-Assistant.git`.
- Cinq commits existants : socle, import Olist, politiques, ingestion versionnée,
  documentation. Leur historique est conservé ; aucun rebase/reset/antidatage.
- Douze fichiers suivis déjà modifiés à l'entrée, et ajouts non suivis depuis 3C.
  `git diff --stat` initial indique 840 insertions/29 suppressions, hors non suivis.
- Aucun fichier indexé au premier audit. Aucun stage, commit ou push effectué ici.

Le diff inspecté inclut code/configuration/dépendances/instructions, avec exclusion
des fichiers de secrets. Le contenu du modèle n'a été affiché qu'après retrait
de sa copie de clé. Le scan signalait `.env.example` ; ce champ est désormais vide,
le fichier `.env` local est resté identique. Les cinq versions historiques locales
du modèle ne contiennent pas la clé courante ni le motif Groq recherché.

`.env`, données brutes, SQLite, caches et résultats R05 sont ignorés. Les seuls
documents sous data destinés au dépôt sont les politiques synthétiques déjà prévues.
Un scan par clé/motifs n'est pas une garantie universelle ; relire les fichiers
sélectionnés avant le checkpoint et contrôler le diff indexé sans exposer les valeurs.
Le contrôle après retrait a examiné 78 fichiers candidats, aucun ignoré pour taille,
avec zéro correspondance de clé courante/motif recherché ; le diff check passe.

## Trois commits cohérents proposés

Ils décrivent **l'état actuel effectivement prêt**, pas une reconstruction fictive
des étapes passées. Les dates seront celles de leur création future autorisée.

| Commit proposé | Fichiers ou portions à sélectionner | Cohérence requise |
|---|---|---|
| `feat: add versioned dense policy retrieval` | `embeddings/`, `retrieval/`, scripts index/search/verify_dense, tests dense, lock 3C, guide dense ; portions config/env example/pyproject/requirements/tests config liées au dense | Package + extras vector-tests/retrieval et configuration ensemble ; pas de cache/poids/collections dans Git |
| `feat: add grounded documentary generation and presentation` | `rag/` complet, script verify_groq, tests réponses/génération/présentation ; portions config/env example/pyproject/requirements liées à generation/langue/diagnostic | Inclure tous les contrats, résolveur, pipeline et présentation importés par le script ; toutes les dépendances nécessaires après commit 1 |
| `docs: close phase 3 and plan retrieval and agent milestones` | README ; audit, architecture, décisions, progression, plans, guides RAG/Groq/contrats/R05 ; nouveaux rapports clôture/phase4/agent/checkpoint ; ajustements AGENTS existants relatifs au fonctionnement actuel | Ne pas publier de résultats bruts, clés ou données ; distinguer historique, tests mocks et réel, implémenté et prévu |

Fichiers partagés : `.env.example`, `config.py`, `pyproject.toml`, `requirements.txt`
et tests de configuration ne peuvent pas être ajoutés aveuglément dans chaque
commit. Sélectionner les hunks par responsabilité, puis vérifier chaque état
indexé, y compris les imports et extras. Si cette séparation demande de créer
des états intermédiaires artificiels, préférer regrouper les deux commits de
fonctionnalités en un checkpoint cohérent, après revue, plutôt que publier un
commit cassé ou simuler un historique plus ancien.

Les documents d'avancement rapportent les essais historiques avec leurs dates
réelles ; les messages de commit n'affirment pas qu'ils avaient été créés à ces dates.

## Contrôles au moment d'une publication autorisée

1. Inspecter à nouveau `git status`, les candidats et le diff indexé ; aucune clé
   réelle dans `.env.example` et aucun fichier ignoré ajouté par force.
2. Vérifier le code/build de chaque checkpoint proposé et les tests pertinents.
   La validation actuelle est 214 tests réussis, Ruff/pip check valides ; une
   sélection partielle de hunks peut nécessiter ses propres contrôles.
3. Demander la validation du contenu concret avant création des commits selon
   AGENTS. Le présent document ne crée aucune autorisation de commit ou de push.
4. Si un push est ensuite demandé, consulter le distant, traiter les divergences
   sans réécriture destructive, et publier seulement après cette autorisation.

Pas de commande `git add .`, de commit automatique ou de push proposé comme
action à exécuter sans revue. Les futures phases 4 et 5 auront leurs propres
incréments ; aucun de leurs fichiers de production n'existe encore.
