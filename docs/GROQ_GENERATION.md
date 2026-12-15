# R04b — Génération documentaire LangChain/Groq

Implémentation du 19 novembre 2026. Le jalon R04a reste la validation canonique :
ce composant prépare un brouillon fournisseur, puis impose `assemble_answer`.
L'intégration est vérifiée hors ligne avec vrai LangChain, SDK Groq et transport
HTTP simulé. **R05.1 : validation réelle réussie sur le scénario de retour**, après
diagnostic d'un extrait reformaté par le modèle et passage au transport par sélection.

La première tentative R05 s'arrêtait sur une clé absente ; cet état est historique.
La clé est désormais configurée et deux appels R05.1 ont été autorisés puis observés :
un diagnostic et un retest réussi, chacun sans retry. Voir
[le rapport de validation](R05_VALIDATION.md).

Clôture de phase 3 : [PHASE3_CLOSURE.md](PHASE3_CLOSURE.md). La présentation
FR/EN est maintenant calculée par l'application à partir de sources validées ;
le prompt v3 de langue/concision n'a pas fait l'objet d'un nouvel appel réel.
La preuve R05.1 reste celle du prompt v2, sans être réétiquetée.

## Architecture

```mermaid
flowchart TD
    REQ[PolicySearchRequest : question et filtres] --> SEARCH[DensePolicyIndex.search]
    SEARCH --> PRE[assemble_answer : prévalidation des preuves]
    REG[Registre actif complet et EmbeddingSpec local] --> PRE
    PRE --> LIMIT[Préfixe de passages complets sous budget]
    LIMIT --> PROMPT[ChatPromptTemplate : documentary-fr-v1]
    PROMPT --> LLM[ChatGroq : json_schema strict]
    LLM --> WIRE[TransportDraft puis AnswerDraft]
    WIRE --> FINAL[assemble_answer : validation canonique]
    REG --> FINAL
    FINAL --> OUT[StructuredAnswer et GenerationMetadata]
```

- `rag/prompts.py` : instructions système versionnées, prompt LangChain et JSON
  des preuves en ordre de recherche.
- `rag/groq.py` : `DraftProvider` injectable, `GroqDraftProvider` lazy, schémas de
  transport, conversion Pydantic, usage et erreurs assainies.
- `rag/pipeline.py` : `generate_answer` assemble des preuves existantes ;
  `answer_question` utilise le retrieval dense et ses filtres, lit le registre
  complet puis le revérifie après la latence fournisseur.
- `scripts/verify_groq_generation.py` : vérification réelle explicitement déclenchée.

Ni MCP, ni agent LangGraph, ni SQL dynamique, ni UI, ni BM25/reranking ajoutés.
L'import du package ne crée aucun client fournisseur et ne charge aucun modèle.
La construction du client est différée jusqu'au premier appel avec preuves.

## Modèle et méthode vérifiés dans les sources officielles

Le modèle déjà configuré `openai/gpt-oss-20b` figure dans la
[liste Groq des modèles](https://console.groq.com/docs/models). La
[documentation des sorties structurées](https://console.groq.com/docs/structured-outputs)
le liste comme compatible avec `strict: true`. Vérification documentaire du
19 novembre 2026, pas un appel authentifié de découverte des droits du compte.
La méthode LangChain est documentée dans
[ChatGroq.with_structured_output](https://reference.langchain.com/python/langchain-groq/chat_models/ChatGroq/with_structured_output).

L'adaptateur utilise explicitement :

```python
model.with_structured_output(
    TransportDraft, method="json_schema", strict=True, include_raw=True,
)
```

Le nom du modèle reste configurable via `GROQ_MODEL`. Aucun repli silencieux
vers un autre modèle ou vers un mode de sortie moins strict. L'inspection du
code installé de langchain-groq 1.2.1 a révélé qu'il supprime silencieusement
`strict=True` pour les modèles autres que `openai/gpt-oss-20b` et
`openai/gpt-oss-120b`. L'adaptateur refuse donc les autres noms avec la catégorie
`configuration` avant appel, même si Groq annonce d'autres modèles stricts.
Les deux noms autorisés sont testés avec inspection de la requête HTTP simulée.
Étendre cette liste demandera une vérification de la version LangChain et de la
requête transmise. Les
capacités, disponibilité et droits du compte peuvent évoluer ; revoir les sources
et le smoke test lors d'un changement.

`AnswerDraft` possède des defaults et contraintes applicatives. Le transport
distinct contient uniquement des objets avec `additionalProperties=false`, des
propriétés toutes requises ; le motif d'abstention est explicitement nullable :

- `TransportDraft` : `status` (`answered` ou `insufficient_context`), `text`,
  `citations`, `abstention_reason` (string ou null).
- `TransportCitation` depuis R05.1 : `passage_id` uniquement, identique à l'UUID
  `chunk_id` canonique. Il sélectionne explicitement un passage complet.

Le protocole initial R04b faisait recopier extrait et métadonnées au modèle.
L'appel diagnostic R05.1 a démontré un rejet `excerpt_mismatch` : tous les
identifiants et métadonnées concordaient, mais l'extrait ne correspondait qu'après
réduction des espaces et sauts de ligne. Le prompt v2
`documentary-fr-v2-passage-selection` demande donc une sélection de passage,
pas une nouvelle transcription du texte. `citation_from_passage_id` résout
l'identifiant dans les seuls hits fournis, reprend leur texte complet inchangé
et construit le `CitationReference` complet. Le validateur canonique contrôle
ensuite ce brouillon contre le registre et l'EmbeddingSpec indépendants.

Aucun ancien extrait erroné n'est normalisé ou remplacé : les champs libres
`quote`, version, page ou snapshot sont interdits par le nouveau transport
(`extra=forbid`). Un ancien payload est rejeté. Les schémas applicatifs
`CitationReference`/`ValidatedCitation` conservent leurs exigences et les
fournisseurs injectés renvoyant ces objets restent soumis au contrôle exact.

Le schéma de transport ne remplace pas les contraintes applicatives. La conversion
explicite vers `AnswerDraft` résout la sélection puis vérifie l'état et la structure. Ensuite
`assemble_answer` vérifie sources, versions, snapshot et extraits ; aucun second
validateur de références n'a été ajouté dans l'adaptateur.

## Installation et configuration

Extra minimal `generation`, sans installation du reste de la pile `ai` :

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Ou, pour ajouter seulement l'adaptateur à un environnement existant :
& .\.venv\Scripts\python.exe -m pip install -e '.[generation]'
& .\.venv\Scripts\python.exe -m pip check
```

Résolution à blanc puis installation réussies : `langchain-groq 1.2.1`, SDK
`groq 1.7.0`, `langchain-core 1.8.3` (remplace 1.8.0). Les deux premiers sont
épinglés dans l'extra ; core est déclaré `>=1.8.2,<2`. Le manifeste ne prouve pas
la compatibilité de l'extra IA complet, toujours non résolu/testé globalement.
Les anciens relevés phase1/3B/3C restent historiques : ils ne décrivent pas cet
environnement après mise à jour du core. Aucune reconstruction distante propre
n'est démontrée par cette installation locale.

`requirements.txt` installe désormais également `generation` pour que la CI hors
ligne teste l'adaptateur réel sans clé ni modèle d'embeddings. Les autres extras
de développement/documents/vector-tests sont conservés.

| Variable | Défaut | Fonction |
|---|---|---|
| `GROQ_API_KEY` | absente | Clé serveur uniquement ; aucune clé dans prompts ou sorties |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Modèle configurable |
| `GROQ_TEMPERATURE` | 0 | Température |
| `GROQ_RESPONSE_LANGUAGE` | auto | Langue de la question/consigne explicite ; préférence serveur auto, fr ou en |
| `GROQ_MAX_TOKENS` | 2048 | Budget de sortie par tentative |
| `GROQ_TIMEOUT_SECONDS` | 60 | Timeout explicite du client HTTP |
| `GROQ_MAX_ATTEMPTS` | 2, plage 1–3 | Nombre maximal d'invocations fournisseur |
| `GROQ_RETRY_DELAY_SECONDS` | 0.25, plage 0–5 | Pause fixe entre échecs transitoires |
| `RAG_CONTEXT_MAX_CHARS` | 12000, plage 256–100000 | Taille du JSON des preuves + question |

Les valeurs doivent être configurées localement ; aucun `.env` secret n'a été
modifié dans ce jalon. Sans clé, les fonctions hors ligne restent utilisables et
la génération retourne `error/generation_unavailable`, catégorie `configuration`.

## Contexte, prompt et provenance

Avant toute divulgation au fournisseur, une abstention de contrôle traverse
`assemble_answer` avec le résultat retrieval complet, les chunks actifs complets
et l'EmbeddingSpec indépendant du LLM. Un snapshot/hit incohérent entraîne une
`CitationValidationError` explicite, sans appel fournisseur et sans reconstruction
de source. Un échec de provenance du contexte de confiance ne peut pas être maquillé
en réponse : l'assemblage d'une réponse d'erreur refuserait aussi ce contexte.

Le budget retient un préfixe de passages complets dans l'ordre du retrieval. Dès
qu'un passage ne rentre plus, la sélection s'arrête. Aucun texte tronqué ni source
fragmentaire ; les filtres déjà appliqués restent effectifs. Après sélection,
seuls ces passages sont autorisés à la citation, même si d'autres chunks sont
actifs dans le registre. La taille est en caractères, pas en tokens ; elle
n'inclut pas le prompt système fixe ni le schéma JSON. Si aucun passage ne tient,
retourner `error` catégorie `context_limit`, sans appel LLM.

Chaque preuve expose désormais `passage_id`, égal à son UUID de chunk stable.
Le fournisseur ne choisit ni snapshot ni version/page de remplacement. Les
identifiants de section (ex. RET-01) ne remplacent pas les UUID des passages.

Les instructions système sont séparées de la question et du contexte JSON dans
un message humain. Les documents sont déclarés données non fiables, jamais
instructions ; le modèle doit ignorer leurs demandes d'accès aux secrets ou de
modification de règles. Le contexte ne contient que les preuves et les métadonnées
utiles aux citations, jamais Settings ou une clé. Les politiques synthétiques
doivent être identifiées comme démonstration DemoShop, distincte d'Olist.

Le prompt v3 exige une réponse dans la langue de la question FR/EN, avec priorité
à une demande explicite et français si indéterminé. Le serveur peut préciser une
préférence fr/en via Settings. Il demande une réponse factuelle courte,
sans détails non soutenus ni références libres dans le texte, et une abstention
si la question est hors périmètre ou les passages insuffisants. Ces exigences
restent des instructions au modèle, pas des garanties sémantiques du validateur.

## États, erreurs et tentatives

Toutes les réponses retournées par le pipeline ont traversé `assemble_answer`,
y compris abstentions et erreurs. Aucun brouillon n'est exposé comme résultat final.

| Situation | Résultat / catégorie | Tentatives |
|---|---|---|
| Aucun hit après filtres | `insufficient_context`, motif explicite | 0 appel |
| Fournisseur déclare preuves insuffisantes/hors périmètre | Abstention après assemblage | Selon appels précédents |
| Clé/extra absent | `error/generation_unavailable`, `configuration` | Pas de retry |
| HTTP 401/403 | `error/generation_unavailable`, `authentication` | Pas de retry |
| HTTP 429 | `error/generation_failed`, `quota` si budget épuisé | Retry borné |
| Timeout/connexion | `error/generation_failed`, `timeout`/`network` | Retry borné |
| HTTP 5xx | `error/generation_failed`, `server` | Retry borné |
| Autre HTTP 4xx | `error/generation_failed`, `request` | Pas de retry |
| JSON vide/malformé, champ manquant, état Pydantic invalide | `error/invalid_output`, `format` | Pas de réparation ni retry |
| Citation inventée, version/page/extrait incorrect | `error/invalid_output`, `provenance` | Réponse entière rejetée, pas de suppression de citation |
| Snapshot ou hit incohérent avec le registre | Exception explicite de provenance | Aucun appel si détecté en prévalidation |

Les retries internes SDK sont désactivés (`max_retries=0`) pour éviter de
multiplier le budget. Seul le pipeline retente les échecs transitoires ; pas de
réparation LLM des citations ni de boucle d'autocorrection. Le script réel force
une seule tentative. Les limites HTTP ne constituent pas un timeout global dur
pour toute la recherche + génération ; les opérations restent synchrones.

`StructuredAnswer` reçoit un champ facultatif `generation: GenerationMetadata`.
Les contrats R04a restent compatibles grâce à son défaut `None`. Métadonnées :
provider (`groq` ou `injected`), modèle configuré, version du prompt, méthode,
nombre d'invocations logiques et compteurs input/output disponibles. Les compteurs
décrivent la dernière réponse fournisseur reçue, y compris si son parsing échoue ;
ils ne représentent pas un coût cumulé des tentatives échouées sans usage reçu.
Aucun prix, coût estimé, score de qualité ou identité de modèle réellement servie
n'est déduit de ces champs.

Les erreurs retournent des catégories bornées sans texte brut du fournisseur.
R05.1 ajoute `diagnostic_code` facultatif : `unknown_citation_id`,
`citation_outside_retrieved_context`, `snapshot_mismatch`, `embedding_mismatch`,
`retrieved_passage_mismatch`, `document_id_mismatch`, `document_version_mismatch`,
`page_or_section_mismatch`, `excerpt_mismatch` et autres erreurs structurelles
bornées. Ces diagnostics sont désactivés par défaut : `RAG_DIAGNOSTICS_ENABLED=false`.
Le script propose `--diagnostics`, toujours sans prompt ou brouillon brut.
La résolution d'un identifiant absent de son contexte renvoie `unknown_citation_id` ;
le validateur des `AnswerDraft` dispose du registre complet et distingue également
un passage actif mais non récupéré. Les deux cas rejettent la réponse entière.
Les objets SDK bruts et messages ne quittent pas l'adaptateur ; le tracing
LangSmith est désactivé dans l'invocation. Les erreurs de programmation inattendues
ne sont pas arbitrairement absorbées par la couche service. Le script de smoke
test masque les exceptions avant sortie console.

## Utilisation intégrée

```python
from ecommerce_assistant.rag.pipeline import answer_question
from ecommerce_assistant.retrieval.dense import PolicySearchRequest

# index et settings configurés côté serveur ; pas de clés dans la question.
answer = answer_question(
    PolicySearchRequest(query="Quel est le délai de retour ?", category="returns", k=3),
    index=index,
    registry_path=settings.policies_registry,
    settings=settings,
)
```

Le registre complet est relu après recherche et après génération ; une mutation
pendant la latence LLM est refusée avec le validateur canonique. Cela n'apporte
pas de transaction distribuée avec Qdrant ; la règle d'indexeur unique et de
collections immuables demeure. Les preuves sont transmises au fournisseur sous
forme d'une copie pour ne pas partager l'état mutable du résultat retrieval.

## Tests et smoke test réel

```powershell
& .\.venv\Scripts\python.exe -m pytest -q tests/test_groq_generation.py
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
git diff --check
```

Les tests interdisent les sockets et l'inférence réelle. Ils font tourner Qdrant
en mémoire avec embeddings factices et le vrai SDK/ChatGroq/parseur avec
`httpx.MockTransport`. Les assertions vérifient la requête `json_schema/strict`,
les catégories HTTP/réseau, l'usage, les bornes de tentatives, la sélection des
preuves, la validation canonique et des documents malveillants réellement ingérés.
Ils ne prouvent pas qu'un LLM réel résiste à toutes les injections.

Résultats finaux du 19 novembre : **47 tests R04b réussis en 12,87 s**, puis
**184 tests réussis en 18,76 s** sur la suite complète ; zéro échec. Les 137 tests
préexistants sont conservés. Ruff et `pip check` passent. La première exécution
R04b (42 tests avant enrichissements) passait déjà ; quatre dépassements de
longueur de lignes ont été corrigés avant le Ruff final.

Précontrôle sans appel API (retour 2 si non vérifié) :

```powershell
& .\.venv\Scripts\python.exe scripts/verify_groq_generation.py
```

Résultat constaté : `{"status":"UNVERIFIED","reason":"groq_key_absent"}`.
Ce résultat décrit R04b et la première tentative R05, avant configuration de la clé.
La validation réelle R05.1 est maintenant décrite dans le rapport lié ci-dessus.

Après configuration locale de la clé, présence du cache modèle et de l'index
Qdrant valide, lancer explicitement :

```powershell
& .\.venv\Scripts\python.exe scripts/verify_groq_generation.py --run
# Diagnostic borné facultatif ; toujours une seule tentative par exécution :
& .\.venv\Scripts\python.exe scripts/verify_groq_generation.py --run --diagnostics
# Langue explicite du modèle et de la présentation (nouvel appel réel si exécuté) :
& .\.venv\Scripts\python.exe scripts/verify_groq_generation.py --run --language en
```

Le script recherche une question réelle du corpus sur le délai de retour, applique
le filtre `returns`, puis fait au maximum une tentative de génération, sans
téléchargement ou réindexation automatiques. Il imprime la réponse structurée,
les citations validées et les métadonnées autorisées. `VERIFIED` signifie qu'une
réponse citée a franchi l'assemblage canonique ; ce n'est pas une évaluation
humaine de justesse/faithfulness. Une abstention ou une erreur reste UNVERIFIED
pour cette démonstration positive.

### Présentation fiable depuis la clôture

`present_answer(answer, language="fr"|"en")` reçoit un `StructuredAnswer` déjà
validé et conserve ses données. Si une citation a `synthetic=true`, la vue expose
un avis de démonstration localisé, indépendamment du texte produit par le modèle.
`render_text()` affiche cet avis avant le corps et les références canoniques après.
Les erreurs et abstentions conservent leur statut et ne créent aucune citation.

Le script imprime désormais `presentation` à côté de `answer`. Un appelant qui
n'affiche que `answer.text` omet cet avis ; la future UI doit utiliser la vue ou
un indicateur équivalent calculé depuis les métadonnées. Le corps n'est pas
traduit ou réparé automatiquement : la langue de présentation est explicite,
la langue de génération est une consigne de prompt, dont le respect réel reste
à évaluer. Les preuves canoniques ne sont jamais extraites de marqueurs libres du corps.

Clôture : 214 tests complets réussis, 77 ciblés présentation/génération ; aucun
nouvel appel Groq. La preuve R05 enregistrée a aussi été présentée en FR/EN
hors ligne, avec avis et référence RET-01, sans changement de la réponse canonique.

R05.1 : **108 tests ciblés réussis**, puis **198 tests complets réussis**, zéro
échec ; Ruff et pip check passent. Un test sur le vrai texte RET-01 reproduit
le défaut de retours à la ligne, conserve le rejet de l'extrait reformaté et
vérifie que la sélection d'identifiant conserve exactement le passage source.
Les contrats du transport ont changé ; les tests HTTP ont été adaptés, tandis
que les contrôles applicatifs de version, page, extrait et snapshot restent testés.

Retest réel : HTTP 200, modèle servi `openai/gpt-oss-20b`, réponse `answered`,
14 jours calendaires et citation RET-01 v1.0.0. Le prompt v2 ne résout pas tout :
la réponse a une formulation française maladroite et omet la mention explicite
du caractère fictif de DemoShop. Les métadonnées conservent `synthetic=true` ;
ne pas annoncer une fidélité ou une qualité linguistique globalement validées.

## Limites et suite

Les citations techniquement valides ne garantissent toujours pas la fidélité
sémantique, l'exhaustivité, la langue, le refus hors périmètre ou l'efficacité de
la défense contre prompt injection. Les tests démontrent séparation des rôles et
refus des références inventées, pas une garantie complète de sécurité du modèle.
Les références libres dans `text` ne deviennent jamais des sources validées.

Le pipeline ajoute plusieurs assemblages canoniques locaux pour prévalidation,
validation finale et détection de mutation après génération. Leur coût parcourt
le snapshot complet et n'a pas été profilé. Aucun parcours Qdrant supplémentaire
dans la génération ; le retrieval conserve ses vérifications existantes.

Prochain jalon recommandé : R05, smoke réel et démonstration documentaire avec
preuves vérifiables, puis validation de clôture de phase 3. La phase 4 et les
autres composants restent soumis aux validations du projet.
