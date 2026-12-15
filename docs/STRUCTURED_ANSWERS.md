# Jalon 3D — Réponses structurées et citations vérifiables hors ligne

Ce guide décrit le socle R04a. L'adaptateur R04b est maintenant implémenté ;
voir [GROQ_GENERATION.md](GROQ_GENERATION.md). Les résultats R04a ci-dessous
restent historiques. `StructuredAnswer` dispose désormais d'un champ facultatif
`generation` pour les diagnostics R04b ; les constructions existantes restent valides.
R05.1 conserve les règles d'extrait exact ci-dessous et ajoute une résolution de
sélections de passages complets avant assemblage : le modèle ne recopie plus
quote ou métadonnées. Les vieux payloads de transport ne sont pas réparés ; ils
sont refusés. Le diagnostic détaillé est facultatif et désactivé par défaut.
La clôture ajoute `rag/presentation.py`, une vue FR/EN distincte du contrat
canonique : avis synthétique dérivé des métadonnées citées, références calculées,
corps et statuts conservés. Elle n'autorise et ne répare aucune citation.

Ce jalon représente et valide une réponse documentaire. Il ne génère pas de texte
avec un LLM. Les exemples et tests sont déterministes, sans API, modèle chargé,
serveur Qdrant, modification du registre ou téléchargement. Aucune dépendance ajoutée.

## Composants et frontière de confiance

```mermaid
flowchart LR
    REG[Registre actif complet de confiance] --> V[assemble_answer]
    SPEC[Contrat embeddings de confiance] --> V
    R[PolicySearchResponse de la requête] --> V
    D[AnswerDraft non fiable] --> V
    V --> A[StructuredAnswer avec références calculées]
    V --> E[CitationValidationError ou ValidationError]
```

- `rag/models.py` : contrats Pydantic immuables, champs supplémentaires interdits,
  invariants d'état et sérialisation JSON.
- `rag/answers.py` : fonction pure `assemble_answer`, validation des preuves et
  normalisation déterministe ; aucune I/O.
- `tests/test_rag_answers.py` : ingestion réelle de petites fixtures en registre
  temporaire, faux résultats de recherche et brouillons explicitement déterministes.

Le futur fournisseur produira uniquement un `AnswerDraft`. Le code applicatif
fournira séparément le résultat de recherche, les chunks actifs complets et
l'`EmbeddingSpec` attendu. Le fournisseur ne doit jamais choisir ces deux dernières
autorités. Le texte libre du fournisseur n'est pas une référence documentaire.

Le résultat d'assemblage est lié à un instantané fourni par l'appelant. Le module
ne rouvre ni le registre, ni les fichiers sources, ni Qdrant : il ne prouve pas que
l'état n'a pas changé depuis leur lecture. L'intégration devra obtenir les chunks
via `read_active_chunks` après recherche ; si le registre a changé, l'empreinte
différera et l'assemblage échouera. Le contrat embeddings doit venir de la même
configuration locale que l'encodeur, indépendamment du brouillon et de ses claims.

## Contrats

| Modèle | Champs et signification |
|---|---|
| `CitationReference` | Claim non fiable : `chunk_id`, `document_id`, `version`, `snapshot`, `quote`, `page_number`, `section_id` |
| `AnswerDraft` | `status`, `text`, `citations`, `abstention_reason`, `error_code` ; future sortie structurée du fournisseur |
| `ValidatedCitation` | `number`, `snapshot`, `chunk` canonique complet (texte + `ChunkMetadata` existant), `quote`, `display_reference` dérivée |
| `StructuredAnswer` | État validé + `query`, `snapshot`, `embedding`, `retrieved_chunk_ids` autorisés et citations validées |

Les statuts sont :

- `answered` : texte non blanc et au moins une citation ; aucun motif d'abstention
  ou code d'erreur.
- `insufficient_context` : texte vide, aucune citation, motif non blanc obligatoire,
  aucun code d'erreur. Possible même si certains passages sont disponibles.
- `error` : texte vide, aucune citation ni motif d'abstention, code borné obligatoire :
  `generation_unavailable`, `generation_failed` ou `invalid_output`.

Le code d'erreur représente un état ; aucun fournisseur n'est appelé par ce module.
Les erreurs brutes et configurations ne doivent pas devenir du texte de réponse.
Le motif d'abstention reste du texte non fiable, sans garantie de pertinence sémantique.

La provenance n'est pas reconstruite à partir des dires du fournisseur : le chunk
canonique conserve les champs existants (source, nom, catégorie, langue, version,
date d'effet, caractère synthétique, hash, page/section, lignes, offsets, date
d'ingestion et empreinte du chunking). Les lignes d'un PDF correspondent au texte
extrait de sa page, pas à une localisation graphique vérifiée.

## Validations réalisées

1. Revalider les modèles à partir de leurs dumps : un `model_copy` sans validation
   ne doit pas permettre de contourner les invariants du brouillon.
2. Refuser les IDs dupliqués dans le snapshot actif complet.
3. Recalculer `snapshot_fingerprint(active_chunks, embedding)` avec la fonction
   existante ; comparer le snapshot et l'EmbeddingSpec au résultat de recherche.
4. Comparer le texte et toutes les métadonnées de chaque hit au chunk actif autorisé,
   y compris pour les hits non cités. Un hit inconnu ou altéré entraîne un refus.
5. Autoriser uniquement les chunks réellement présents dans les hits de cette
   recherche. Un chunk actif mais non récupéré est interdit à la citation.
6. Comparer document, version, snapshot, page et section de chaque claim à la preuve
   canonique. Une page absente reste `null` ; aucun numéro n'est inventé.
7. Exiger un extrait non blanc, sous-chaîne exacte du passage ; conserver espaces
   et ponctuation. Aucune correction approximative de citation.
8. Après validation de tous les claims, dédupliquer par `(chunk_id, quote)`, trier
   lexicalement et numéroter à partir de 1. Deux extraits distincts du même passage
   restent deux citations. Un doublon invalide n'est jamais masqué.
9. Construire `display_reference` avec `citation_for` et le numéro attribué par le
   code. Le champ libre `PolicyHit.citation` est ignoré comme autorité d'affichage.
10. Conserver les invariants à la relecture JSON : extrait contenu dans le chunk,
    référence affichée cohérente, numérotation séquentielle, snapshots concordants,
    IDs cités inclus dans les IDs récupérés, état de réponse cohérent.

Une incohérence lève `CitationValidationError` (sous-classe de `ValueError`) avec
un message fixe sans extrait. Une entrée structurellement invalide lève la
`ValidationError` Pydantic existante. Aucun de ces échecs n'est silencieusement
converti en réponse, abstention ou source de remplacement. Les futures couches
CLI/UI devront masquer les détails des erreurs de validation avant affichage.

La relecture JSON ne réauthentifie pas un résultat archivé contre des sources
externes : ses invariants internes passent, mais pour réautoriser la provenance,
il faut repasser par l'assemblage et un contexte de confiance.

## Exemple d'entrée et de sortie

Cet exemple reçoit un `PolicySearchResponse` déjà obtenu par l'appelant. Il ne
fait pas de recherche et ne prétend pas produire une génération LLM :

```python
from ecommerce_assistant.rag.answers import assemble_answer
from ecommerce_assistant.rag.models import AnswerDraft, CitationReference

# retrieval, active_chunks et embedding sont fournis par l'application/test.
# active_chunks est le snapshot COMPLET, pas uniquement retrieval.hits.
if retrieval.hits:
    chunk = retrieval.hits[0].chunk
    reference = CitationReference(
        chunk_id=chunk.metadata.chunk_id,
        document_id=chunk.metadata.document_id,
        version=chunk.metadata.version,
        snapshot=retrieval.snapshot,
        page_number=chunk.metadata.page_number,
        section_id=chunk.metadata.section_id,
        quote=chunk.text,
    )
    draft = AnswerDraft(
        status="answered",
        text="Exemple déterministe : consulter l'extrait cité.",
        citations=(reference,),
    )
else:
    draft = AnswerDraft(
        status="insufficient_context",
        abstention_reason="Aucun passage récupéré.",
    )

answer = assemble_answer(
    draft, retrieval, active_chunks=active_chunks, embedding=embedding,
)
print(answer.model_dump_json(indent=2))
```

Pour le premier cas, la sortie contient `status="answered"`, le texte déterministe
ci-dessus, la query/snapshot/embedding de confiance et une citation numérotée 1.
Son chunk, son extrait et ses métadonnées sont ceux réellement fournis, sans UUID,
hash ou source inventés pour la documentation. La référence a la forme produite
par le code : `[1] <nom>, v<version>, <section ou page>, lines <début>–<fin> [<chunk_id>]`.

Pour le second cas, l'entrée `AnswerDraft` sérialisée est exactement :

```json
{
  "status": "insufficient_context",
  "text": "",
  "abstention_reason": "Aucun passage récupéré.",
  "error_code": null,
  "citations": []
}
```

La sortie conserve cet état et ajoute les champs de contexte. `retrieved_chunk_ids`
et `citations` sont vides. Aucun résultat positif n'est généré automatiquement à
partir d'un score de similarité.

Les exemples exécutables complets sont les fixtures et tests de
`tests/test_rag_answers.py`, notamment la sérialisation aller/retour, la page PDF
(métadonnées de fixture, pas nouvelle extraction PDF) et l'abstention.

## Limites et coût

Une citation techniquement valide ne prouve pas que le texte répond à la question,
que la source est suffisante, ni que chaque affirmation est fidèle. Un test
montre explicitement qu'un texte sémantiquement faux peut passer avec des citations
techniquement correctes. Ces questions relèvent du futur benchmark de faithfulness.
Le texte libre n'est pas analysé pour en extraire des références ; seule la liste
structurée fait autorité. Une future UI devra afficher ce texte comme contenu
non fiable et présenter les références depuis `ValidatedCitation`.

L'assemblage reparcourt le snapshot complet pour validation et empreinte, puis les
hits et références : coût linéaire dans la taille du snapshot et les textes,
hors tri des citations et recherches de sous-chaînes. Il ne rajoute aucun parcours
Qdrant aux deux vérifications de recherche existantes. Aucun profil de performance
spécifique à cet assemblage n'a été mesuré ; les durées pytest ne sont pas une
mesure de latence de service.

Optimisation proposée, non implémentée : mesurer séparément copie, empreinte et
validation sur 32/1 000/10 000 chunks (p50/p95), puis envisager un contexte immuable
mis en cache par empreinte complète et contrat embeddings. Toute réutilisation
devra contrôler que le registre a toujours la même empreinte et conserver les
contrôles des hits et du sous-ensemble autorisé ; ne pas supprimer les garanties
pour gagner du temps.

## Validation et suite

```powershell
& .\.venv\Scripts\python.exe -m pytest -q tests/test_rag_answers.py
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pip check
git diff --check
```

Résultats du 19 novembre 2026 : 47 nouveaux tests réussis en 4,32 s ; suite
complète de 137 tests réussis en 8,96 s. Le premier run du module comptait
39 réussites et 1 échec de round-trip JSON des références calculées, corrigé
avant ces résultats. Les tests bloquent les connexions socket et l'encodage réel.

Prochain jalon : adaptateur LangChain/Groq renvoyant `AnswerDraft` via sortie
structurée (schéma JSON disponible avec `AnswerDraft.model_json_schema()`).
Le traitement des passages comme données non fiables, les messages système, les
retries et les erreurs fournisseur appartiennent à cet adaptateur futur. La
validation restera une étape applicative obligatoire après le fournisseur.
Pas de LangGraph complet, MCP, Streamlit ou benchmark ajouté ici.
