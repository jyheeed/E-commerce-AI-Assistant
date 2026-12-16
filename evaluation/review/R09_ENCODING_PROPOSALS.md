# R09 — propositions de correction d’encodage

Les JSON étaient valides en UTF-8, sans BOM. En revanche, des caractères accentués
et des apostrophes avaient déjà été remplacés par des `?` littéraux. Aucun historique
Git des fichiers R09 ni texte original alternatif n’est disponible. Ces caractères
perdus ne sont donc pas décodables automatiquement.

Les réponses ci-dessous ont été corrigées au regard des passages DemoShop anglais
référencés. Pour les questions, la formulation française est une proposition
linguistique conservant l’intention apparente, à confirmer par les réviseurs.
**Aucune correction n’a été validée humainement.** Les identifiants, splits, qrels
et statuts `PENDING_HUMAN_REVIEW` sont inchangés.

| ID | Champ | Avant (extrait enregistré) | Après (proposition) |
|---|---|---|---|
| q-002 | Question | `d?hygi?ne scell? … ?cart? … d?faut` | `d’hygiène scellé … écarté … défaut` |
| q-002 | Réponse | `L?exclusion … l??valuation … fen?tre … apr?s … z?ro` | `L’exclusion … l’évaluation … fenêtre … après … zéro` |
| q-004 | Question | `re?ois … ab?m? … r?duit … d?lai` | `reçois … abîmé … réduit … délai` |
| q-004 | Réponse | `recommand? … r?duit … endommag? confirm?` | `recommandé … réduit … endommagé confirmé` |
| q-005 | Réponse | `L?article doit ?tre inutilis? … d?origine … d?hygi?ne … personnalis?s` | `L’article doit être inutilisé … d’origine … d’hygiène … personnalisés` |
| q-007 | Réponse | `l?identifiant … concern?s` | `l’identifiant … concernés` |
| q-009 | Question | `approuv? … rembours?s … co?t … l??tiquette` | `approuvé … remboursés … coût … l’étiquette` |
| q-009 | Réponse | `rembours?s … co?t communiqu? … d?duit … l?article` | `remboursés … coût communiqué … déduit … l’article` |
| q-010 | Réponse | `provider may then take 3?10 business days` | `provider may then take 3 to 10 business days` |
| q-011 | Question | `confirm? … r?ception` | `confirmé … réception` |
| q-011 | Réponse | `confirm? … proc?dure … n?cessite … r?serve … pay?s` | `confirmé … procédure … nécessite … réserve … payés` |
| q-016 | Question | `l?estimation … d?pass?e … inchang?` | `l’estimation … dépassée … inchangé` |
| q-016 | Réponse | `l?estimation affich?e … n?a pas chang? … ouvr?s … d?clenche` | `l’estimation affichée … n’a pas changé … ouvrés … déclenche` |
| q-018 | Question | `Apr?s … approuv? … mettre ? afficher` | `Après … approuvé … mettre à afficher` |
| q-018 | Réponse | `approuv? … confirm?s … l?initie … ouvr?s … 3 ? 10` | `approuvé … confirmés … l’initie … ouvrés … 3 à 10` |
| q-020 | Réponse | `d?pend … n?est pas pr?cis?` | `dépend … n’est pas précisé` |
| q-021 | Question | `? livr? ? suffit-il ? prouver qu?un … contest? … ?t? re?u` | `« livré » suffit-il à prouver qu’un … contesté … été reçu` |
| q-021 | Réponse | `? livr? ? … ? prouver … r?ception … d?un … contest?; … enqu?ter` | `« livré » … à prouver … réception … d’un … contesté ; … enquêter` |
| q-023 | Question | `d?lais … estim?s …` | `délais … estimés …` |
| q-023 | Réponse | `estim? ? 3?7 … l?express ? 1?3 … ouvr?s … exp?dition … pr?paration` | `estimé entre 3 et 7 … l’express entre 1 et 3 … ouvrés … expédition … préparation` |
| q-025 | Question | `d?lai … pr?paration … ? la cr?ation … ? la confirmation` | `délai … préparation … à la création … à la confirmation` |
| q-025 | Réponse | `pr?paration … apr?s … ? la cr?ation … jusqu?? … ouvr?s … ?tre confirm?` | `préparation … après … à la création … jusqu’à … ouvrés … être confirmé` |
| q-027 | Question | `? v?rifier … post-exp?dition … a ?t? respect?e` | `à vérifier … post-expédition … a été respectée` |
| q-027 | Réponse | `fen?tres … d?crivent … op?rations … d?Olist … ? v?rifier … apr?s exp?dition` | `fenêtres … décrivent … opérations … d’Olist … à vérifier … après expédition` |
| q-030 | Question | `?tre fractionn?s sans int?r?ts` | `être fractionnés sans intérêts` |
| q-030 | Réponse | `carte de cr?dit … ?tre r?partis … int?r?ts … d?au moins` | `carte de crédit … être répartis … intérêts … d’au moins` |
| q-034 | Question | `envoy? … donn?es` | `envoyé … données` |
| q-034 | Réponse | `envoy? … d?origine … s?curit? … d?authentification ? usage` | `envoyé … d’origine … sécurité … d’authentification à usage` |
| q-036 | Question | `accept?e … exp?dition … pay?e … rembours?s` | `acceptée … expédition … payée … remboursés` |
| q-036 | Réponse | `pay?s … n?est … n?cessaire … l?acceptation` | `payés … n’est … nécessaire … l’acceptation` |
| q-038 | Question | `qu?il … annul? … op?rationnel v?rifi?` | `qu’il … annulé … opérationnel vérifié` |
| q-038 | Réponse | `L?assistant … r?gles … pr?tendre … annul? … lanc? … op?rationnel v?rifi?` | `L’assistant … règles … prétendre … annulé … lancé … opérationnel vérifié` |
| q-040 | Question | `d?j? annul?e` | `déjà annulée` |
| q-042 | Question | `donn?es` | `données` |
| q-042 | Réponse | `l?identifiant … concern?s … probl?me … ab?m? … donn?es … d?authentification` | `l’identifiant … concernés … problème … abîmé … données … d’authentification` |
| q-043 | Question | `proc?dure … d?annulation` | `procédure … d’annulation` |
| q-043 | Réponse | `demande d?annulation` | `demande d’annulation` |
| q-044 | Question | `num?ro … t?l?phone … r?el` | `numéro … téléphone … réel` |
| q-044 | Réponse | `ne d?finit pas … d?adresse … num?ro … t?l?phone` | `ne définit pas … d’adresse … numéro … téléphone` |
| q-047 | Question | `?l?ments … l??valuation … d?un … l?exclusion … ?valuation` | `éléments … l’évaluation … d’un … l’exclusion … évaluation` |
| q-047 | Réponse | `D?crire … d?faut … l?identifiant … L?exclusion … d?hygi?ne … n?exclut … l??valuation` | `Décrire … défaut … l’identifiant … L’exclusion … d’hygiène … n’exclut … l’évaluation` |
| q-049 | Question | `?tablit … droits l?gaux` | `établit … droits légaux` |
| q-049 | Réponse | `r?gles … d?terminent … droits l?gaux … ? une juridiction` | `règles … déterminent … droits légaux … à une juridiction` |

Deux autres réponses anglaises avaient aussi des remplacements visibles et ont été
corrigées depuis les sources : q-033 `provider?s` → `provider's` (PAY-02) et q-041
`Monday?Friday, 09:00?18:00` → `Monday–Friday, 09:00–18:00` (SUP-01).
