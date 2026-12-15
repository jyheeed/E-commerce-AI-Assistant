# R05 — Validation réelle du pipeline documentaire (19 novembre 2026)

## État courant après R05.1 : VALIDATED sur le scénario documentaire

La clé est maintenant **configured**. Après autorisation utilisateur de deux
appels maximum, un diagnostic a reproduit un rejet d'extrait, puis un retest après
correction a réussi : HTTP 200, `StructuredAnswer.status=answered`, **14 jours
calendaires**, citation RET-01 v1.0.0 vérifiée contre Qdrant et le registre réels.
Deux appels effectivement observés, une tentative chacun ; aucun troisième appel.
Les sections R05 initiales ci-dessous conservent le blocage historique de clé.

La clôture suivante a ajouté une présentation synthétique déterministe et un
prompt v3 testé hors ligne, sans nouvel appel fournisseur. La réponse réelle et
les compteurs ci-dessous restent ceux de v2. Voir
[PHASE3_CLOSURE.md](PHASE3_CLOSURE.md) pour les 214 tests et le périmètre de clôture.

### Cause démontrée et portée des preuves

Le premier appel échoué décrit par l'utilisateur (1225 tokens d'entrée, 601 de
sortie) n'avait pas de brouillon conservé. Il est donc impossible de comparer ses
octets a posteriori. L'appel diagnostic autorisé a reproduit le même état final
`invalid_output/provenance`, et permis de distinguer précisément la cause :

- HTTP 200 et parsing/conversion `AnswerDraft` réussis.
- Identifiant `3068bc5a-1def-5e45-9bc2-a8a417b23d9b` : passage RET-01 récupéré.
- Snapshot, document `policy-returns`, version `1.0.0`, page null et section RET-01 :
  tous conformes.
- `quote_exact=false`, mais `quote_matches_after_whitespace_folding=true`.
- Rejet canonique : **`excerpt_mismatch`**, au contrôle `reference.quote in chunk.text`.

La cause observée est une différence d'espacement/retours à la ligne lors de la
recopie de l'extrait par le modèle. Aucun identifiant inventé n'a été observé
dans cet appel. Les trois identifiants du prompt correspondent aux hits et leurs
textes sont inchangés : contexte + question **2102 caractères**, budget 12000,
donc aucune troncature. Les UUID RET-03 et RET-02 sont respectivement
`d69960c3-030c-52fc-8bfe-dc40cc9ed91e` et
`9ca18065-75d2-5907-8d1b-dee134daa9f1`.

### Correction et garanties conservées

Le prompt v2 et `TransportCitation` font sélectionner un passage complet par
`passage_id` (UUID canonique), sans extrait libre ou métadonnées à recopier.
L'application résout cette sélection dans les seuls hits transmis ; elle prend
le texte complet avec ses retours à la ligne et les métadonnées inchangées.
Le `CitationReference` ainsi construit passe toujours par `assemble_answer`
contre le snapshot complet indépendant. Aucun contexte hors retrieval autorisé.

Ce n'est pas une réparation d'une citation invalide : les anciens payloads avec
quote libre sont refusés comme champs supplémentaires du nouveau transport.
Le validateur continue à rejeter les extraits reformatés ; il ne normalise ni
les espaces ni les sauts de ligne. Source, versions, snapshots et données n'ont
pas été modifiés. Les citations portent désormais explicitement sur le passage
complet, pas sur un sous-extrait libre choisi par le modèle.

Un mode `--diagnostics` désactivé par défaut expose seulement un code borné,
sans prompt ou brouillon brut. Les instruments d'observation enregistrent des
comparaisons booléennes ; aucun extrait fournisseur invalide ou secret stocké.

### Deux appels R05.1 autorisés et observés

| Observation | Diagnostic avant correction | Retest après correction |
|---|---|---|
| Horodatage UTC | 2026-11-19 12:37:50 | 2026-11-19 13:00:01 |
| Requêtes HTTP Groq | 1 | 1 |
| HTTP | 200 | 200 |
| Version prompt | documentary-fr-v1 | documentary-fr-v2-passage-selection |
| Modèle | openai/gpt-oss-20b | openai/gpt-oss-20b (nom servi observé) |
| Tokens entrée / sortie reçus | 1225 / 488 | 1191 / 420 |
| Résultat final | error / invalid_output | answered, code retour 0 |
| Diagnostic | excerpt_mismatch | aucun |
| Citations finales | 0 | 1, RET-01 |

Le point d'entrée existant a été appelé avec `--run --diagnostics` sous la même
garde d'une requête HTTP Groq maximum, avec retries SDK désactivés. Le vrai
validateur a été observé, sans le remplacer : prévalidation `insufficient_context`,
résultat `answered`, contrôle final `insufficient_context`. Les deux états de
contrôle sont internes, pas deux abstentions du LLM.

Preuves locales ignorées : `data/processed/policies/r05_1-diagnostic.json` et
`data/processed/policies/r05_1-retest.json`. Aucun prompt ou brouillon intégral
n'y est conservé. La seconde preuve contient la réponse finale validée.

### Réponse réelle, inchangée

> Selon la politique de retour DemoShop, vous disposez de 14 jours calendaires à compter de la date de livraison pour demander un retour d'achèvement de votre choix.

Référence validée : `[1] Return Policy, v1.0.0, RET-01, lines 6–12
[3068bc5a-1def-5e45-9bc2-a8a417b23d9b]`, source `policies/returns.md`,
page null, snapshot
`2671885ac6c70dbf2a1eaad9f0adc381a60be2a0293b9dad835c00ae2b590c18`.
Le quote de sortie est exactement le passage RET-01 complet (397 caractères),
avec ses retours à la ligne, et correspond au registre indépendant.

Revue du scénario : le délai de 14 jours calendaires à compter de la livraison
est correct. Deux limites sont conservées sans embellir le résultat : expression
française « retour d'achèvement de votre choix » maladroite, et absence de mention
explicite « fictif/de démonstration » dans le texte, malgré le prompt. Les
métadonnées `synthetic=true` sont intactes. Ce succès ne constitue pas un benchmark
de faithfulness, de langue, de refus ou de robustesse globale.

### Non-régression R05.1

- Tests ciblés R04a/Groq : **108 passed in 57.79s**, zéro échec.
- Suite complète : **198 passed in 37.69s**, zéro échec (184 avant R05.1).
- Ruff final et pip check : passent, après correction d'une longueur de ligne.
- 14 cas ajoutés : diagnostics bornés, régression RET-01, sélections inconnues
  ou hors contexte, snapshot indépendant et abstention.
- Aucun appel supplémentaire pour les tests ; aucun secret ou volume modifié.

R05 est **VALIDATED pour le scénario défini** (vrai Qdrant, vrai modèle dense,
vrai Groq, réponse et citation conformes aux critères de R05.1). La clôture de
phase 3 reste à revoir avec l'utilisateur ; la phase 4 attend son autorisation.

## Historique — tentative initiale BLOCKED avant configuration de la clé

Infrastructure et retrieval réels validés, mais clé effective **missing**.
Le script avec `--run` s'arrête au précontrôle avec `groq_key_absent`, code retour 2.
**Zéro requête HTTP Groq** : aucune génération réelle, réponse LLM ou citation
de réponse ne peut être présentée comme validée. Le jalon n'est ni VALIDATED ni
PARTIAL (ce dernier exigerait une génération réelle réussie).

## Environnement vérifié

| Élément | Résultat constaté |
|---|---|
| Python | 3.12.10, venv existant |
| LangChain core / langchain-groq / SDK Groq | 1.8.3 / 1.2.1 / 1.7.0 |
| qdrant-client / serveur Qdrant | 1.15.1 / 1.15.5 |
| Sentence Transformers / Torch | 5.7.0 / 2.15.0+cpu |
| Modèle Groq configuré | `openai/gpt-oss-20b` ; aucun modèle réellement appelé |
| Clé au premier précontrôle | `missing` |
| Diagnostic de chargement initial | `.env` absent, variable du processus absente ; seule `.env.example` contient une valeur non vide |

Le code charge volontairement `.env`, pas le modèle versionné `.env.example`.
Aucun défaut de configuration démontré. La configuration locale de la clé a été
laissée à l'utilisateur conformément à l'interdiction de modifier les secrets.
Aucune valeur de clé n'a été affichée, copiée, stockée dans le rapport ou envoyée
à un service externe. Aucun `.env` ajouté à Git.

## Infrastructure Qdrant réelle

Docker était arrêté au premier contrôle : pipe `dockerDesktopLinuxEngine` absent.
Après autorisation, démarrage de Docker Desktop puis `docker compose up -d qdrant`.
Le conteneur existant a redémarré avec son volume, sans suppression ni réindexation.

- Configuration Compose valide, code retour 0.
- Docker Server 28.3.2 ; conteneur `ecommerce-ai-assistant-qdrant-1`.
- Image `qdrant/qdrant:v1.15.5`, exposition locale 127.0.0.1:6333.
- `/healthz` : HTTP 200.
- 32 points Qdrant = 32 chunks actifs du registre SQLite.
- Vecteur nommé `dense`, dimension 384, distance Cosine.
- Alias actif `synthetic_policies`, collection de snapshot :
  `synthetic_policies__dense_2671885ac6c70dbf2a1eaad9f0adc381a60be2a0293b9dad835c00ae2b590c18`.
- Empreinte recalculée à partir du registre complet et de l'EmbeddingSpec :
  `2671885ac6c70dbf2a1eaad9f0adc381a60be2a0293b9dad835c00ae2b590c18`.
- Schéma, identifiants et payloads vérifiés par `_verify_snapshot`.
- Hashes des sources du catalogue comparés aux métadonnées du registre : concordants.

Une vraie recherche a chargé le modèle déjà en cache, sans téléchargement :
`sentence-transformers/all-MiniLM-L6-v2`, révision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CPU, 384 dimensions, limite 256 tokens.
Question : `How many calendar days do I have to request a change-of-mind return?`,
filtre `returns`, k=3. Résultats dans l'ordre : **RET-01, RET-03, RET-02**.
Il s'agit de Qdrant externe réel et d'inférence locale réelle, pas du backend en mémoire.

Preuve locale ignorée par Git : `data/processed/policies/r05-infrastructure.json`,
horodatée `2026-11-19T12:09:28.223850+00:00`.

## Scénario et contrôle des appels

Interface inspectée dans le code et via `--help` :

```powershell
& .\.venv\Scripts\python.exe scripts/verify_groq_generation.py --run
```

Ce scénario utilise la question de retour ci-dessus, le filtre `returns` et
le vrai pipeline. Le script force `groq_max_attempts=1` ; l'adaptateur impose
`max_retries=0` au SDK. Aucun autre scénario réel n'est autorisé par défaut.
En cas de 401/400/429, parsing invalide ou citation incorrecte, arrêter les appels.
Une répétition après correction nécessitera une nouvelle autorisation explicite.

Exécution observée du point d'entrée existant : `main()` de
`scripts/verify_groq_generation.py`, avec `sys.argv` contenant `--run`, via un
wrapper Python temporaire sur stdin. Le wrapper ne remplace pas le pipeline :
il appelle le script et ajoute une garde HTTP limitant Groq à une requête HTTPS
maximum et une observation de la vraie fonction `pipeline.assemble_answer`.
Les valeurs de clé et les réponses fournisseur brutes ne sont pas enregistrées.
Ce sont des instruments d'observation, pas un fournisseur simulé.

Résultat observé à `2026-11-19T12:14:25.743585+00:00` :

```json
{
  "key_status": "missing",
  "configured_model": "openai/gpt-oss-20b",
  "groq_http_requests": 0,
  "http_statuses": [],
  "canonical_assembly_states": [],
  "result": {"status": "UNVERIFIED", "reason": "groq_key_absent"},
  "smoke_exit_code": 2
}
```

Le tableau vide d'assemblages signifie que le précontrôle a arrêté le script avant
le pipeline, pas que le validateur a été contourné. Sa présence et ses contrôles
sont couverts hors ligne. Les preuves du contrôle de retrieval réel sont séparées
de cette tentative de génération.

Preuve locale ignorée par Git : `data/processed/policies/r05-groq-smoke.json`.
Aucune boucle ni seconde tentative fournisseur. Aucun 200/401/400/429 Groq
observé : le prérequis de configuration n'a pas été franchi.

Référence attendue : `RET-01` dans `data/policies/returns.md`, version du catalogue
et identifiant de chunk issus du registre. La règle décrit 14 jours calendaires
après livraison, jour de livraison = jour zéro ; une demande au jour 14 est admise.
Ce sont des politiques fictives DemoShop, sans portée officielle Olist.

## Mini-protocole complémentaire sans nouvel appel API

| Cas | Méthode | Portée de la preuve |
|---|---|---|
| A — Question couverte | Scénario réel initial ci-dessus | BLOCKED : arrêt sur clé effective missing avant tout appel |
| B — Réponse absente/hors périmètre | Test avec fournisseur injecté déclarant une abstention | Le pipeline accepte une abstention cohérente ; ne prouve pas le jugement d'un LLM réel |
| C — Citation invalide | Fournisseur injecté et vrai validateur canonique | IDs/document/version/page/extrait/snapshot invalides rejetés sans exposer le brouillon |
| D — Traçabilité | Tests de provenance et contrôle registre/Qdrant réel | Métadonnées, snapshots et extraits vérifiables ; pas une preuve globale de faithfulness |

## Tests exécutés

| Commande | Résultat |
|---|---|
| `pytest -q tests/test_dense_retrieval.py tests/test_rag_answers.py tests/test_groq_generation.py` | **115 passed in 46.41s**, 0 échec |
| `pytest -q` | **184 passed in 43.44s**, 0 échec |
| `ruff check .` | Tous les contrôles passent |
| `pip check` | Aucune dépendance installée cassée |

Les commandes Python nécessitent l'accès WindowsApps hors sandbox ; les contrôles
Docker ont également nécessité l'accès au profil utilisateur. Les tests restent
hors ligne, avec HTTP simulé et Qdrant en mémoire. Les contrôles d'infrastructure
réels sont des opérations séparées, décrites ci-dessus.

## Diagnostic, corrections et limites

La cause identifiée est une différence entre fichier modèle et configuration
active : `.env.example` n'est pas chargé par Pydantic Settings, `.env` n'existait
pas lors des contrôles et la variable du processus était absente. Les versions
et dépendances requises sont présentes. Aucune erreur fonctionnelle de code n'a
été reproduite dans cette tentative ; aucune correction de production ou règle
de citation affaiblie, aucun nouveau test artificiel ajouté.

L'utilisateur a été invité à configurer `.env` localement et a indiqué qu'il le
ferait puis confirmerait. Un nouveau contrôle et l'exécution du script ont encore
constaté `missing`. Les secrets n'ont pas été copiés ou modifiés par l'agent,
conformément à la mission. Une valeur non vide dans un fichier modèle ne suffit
pas à prouver la validité d'une clé ou son chargement effectif.

Qdrant et le modèle dense réels sont vérifiés sur ce scénario ; les coordonnées
des 32 vecteurs ne sont pas toutes recalculées pour comparaison. Le contrôle
vérifie le schéma, les IDs et payloads, puis exécute une requête réelle. Les
tests automatisés n'attestent pas l'accès Groq, la justesse d'une réponse réelle
ou la résistance sémantique aux injections. Aucune métrique de qualité ou coût API
n'est déduite de l'absence d'appel.

## Reprise requise

1. L'utilisateur configure `GROQ_API_KEY` dans `.env` local (ignoré par Git) ou dans
   l'environnement du processus Python, sans communiquer sa valeur dans le chat.
   Le modèle versionné `.env.example` doit rester sans vraie clé avant tout commit.
2. Recontrôler que Settings retourne `configured`. Aucun changement de code pour
   charger silencieusement un secret depuis le modèle versionné n'est nécessaire.
3. Réaliser le scénario initial avec un appel Groq maximum, puis vérifier réponse,
   citations, pertinence documentaire, statut HTTP et passage réel par l'assembleur.
4. Compléter ce rapport avec les preuves réelles avant clôture de phase 3.

Le volume et les collections restent conservés ; Qdrant reste démarré. Aucun
commit ou push, aucune étape MCP/LangGraph/UI/retrieval avancé commencée.
