# R09 — fiche de revue humaine

Jeu : `demoshop-retrieval-r09-v1` — 50 questions, 63 qrels.

**Toutes les annotations restent `PENDING_HUMAN_REVIEW`.** Cette fiche facilite leur vérification ; elle ne constitue pas une validation humaine.
Les passages ci-dessous sont lus tels quels depuis le registre actif. Cette fiche ne modifie ni les données ni leurs statuts.

Certaines formulations françaises sont des propositions linguistiques : les caractères d’origine remplacés par `?` ne sont pas récupérables depuis les fichiers disponibles. Vérifier chaque proposition dans [le relevé avant/après](R09_ENCODING_PROPOSALS.md) avant validation.

## Consignes

Pour chaque question, les deux membres indiquent séparément si la question et la réponse proposée conviennent, puis corrigent le texte si nécessaire. Pour chaque passage, vérifier l'UUID, la source/version, le texte exact et le niveau : 0 non pertinent (paire omise), 1 partiel, 2 pertinent, 3 directement pertinent et essentiel. Ne pas remplacer un qrel sans passage actif correspondant. Les questions sans réponse doivent conserver zéro passage pertinent si la revue confirme ce statut.

## q-001

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `returns` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
How long after delivery can I request a change-of-mind return, and how is day zero counted?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
A change-of-mind return may be requested within 14 calendar days after delivery. Delivery is day zero, and a request on day 14 is still within the window.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-01, lines 6–12 [3068bc5a-1def-5e45-9bc2-a8a417b23d9b]
- **Texte exact du passage actif :**

```text
## RET-01 — Request deadline

A customer may request a change-of-mind return within 14 calendar days after
delivery. The delivery date is day zero; a request on day 14 is within the window.
The request must include the order identifier and the items being returned.
Calendar days include weekends. This window applies to return requests, not to
the time needed for inspection or refund settlement.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-002

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `returns` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Un article d’hygiène scellé ouvert est-il automatiquement écarté si je signale un défaut ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. L’exclusion du retour de convenance ne supprime pas l’évaluation d’un défaut. La fenêtre de signalement d’un défaut est de 90 jours calendaires après la livraison, le jour de livraison étant le jour zéro.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `9ca18065-75d2-5907-8d1b-dee134daa9f1`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-02, lines 14–19 [9ca18065-75d2-5907-8d1b-dee134daa9f1]
- **Texte exact du passage actif :**

```text
## RET-02 — Item eligibility

For a change-of-mind return, items must be unused, with their accessories and
original packaging. Opened sealed hygiene items and personalized items are excluded
from change-of-mind returns. These exclusions do not exclude assessment of defects
under [WAR-01] or a wrong or transport-damaged item under [RET-04].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `5c70d11f-6bd8-5cae-b4eb-da6981473d62`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-01, lines 6–11 [5c70d11f-6bd8-5cae-b4eb-da6981473d62]
- **Texte exact du passage actif :**

```text
## WAR-01 — Defect reporting window

DemoShop provides a fictional 90-calendar-day defect reporting window after
delivery, with delivery day counted as day zero. A report on day 90 is within the
window. This is separate from the 14-day change-of-mind return window in [RET-01].
Normal use needed to discover a defect does not automatically exclude assessment.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-003

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `returns` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
After return authorization, by when must I hand the parcel to the carrier, and who supplies the label?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The parcel must be handed to the carrier within 7 calendar days after authorization, with the authorization date as day zero. DemoShop supplies the return label.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `d69960c3-030c-52fc-8bfe-dc40cc9ed91e`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-03, lines 21–27 [d69960c3-030c-52fc-8bfe-dc40cc9ed91e]
- **Texte exact du passage actif :**

```text
## RET-03 — Authorization and shipment

The customer must obtain a return authorization from support before sending an
item. After authorization, the customer has 7 calendar days to hand the parcel to
the carrier; the authorization date is day zero. DemoShop supplies a return label.
For a change-of-mind return, the customer pays the return-label cost disclosed
before authorization. No fixed label price is specified in this policy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-004

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `returns` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Si je reçois un article incorrect ou abîmé pendant le transport, le signalement sous 48 heures réduit-il mon délai de retour et qui paie le renvoi ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le signalement sous 48 heures est recommandé, mais ne réduit pas le délai de 14 jours pour demander un retour. Pour un article incorrect ou endommagé confirmé, DemoShop paie le transport retour.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `f21c5471-57bb-5ed2-978d-6f3948be1169`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-04, lines 29–35 [f21c5471-57bb-5ed2-978d-6f3948be1169]
- **Texte exact du passage actif :**

```text
## RET-04 — Wrong or damaged items

Customers should report a wrong item or visible transport damage within 48 hours
of delivery and attach photos where available. This reporting target does not
shorten the 14-day return-request window or the defect warranty window.
DemoShop pays return shipping for a confirmed wrong, transport-damaged or defective
item. Refund amounts and inspection timing are defined in [REF-01] and [REF-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-01` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-01, lines 6–12 [3068bc5a-1def-5e45-9bc2-a8a417b23d9b]
- **Texte exact du passage actif :**

```text
## RET-01 — Request deadline

A customer may request a change-of-mind return within 14 calendar days after
delivery. The delivery date is day zero; a request on day 14 is within the window.
The request must include the order identifier and the items being returned.
Calendar days include weekends. This window applies to return requests, not to
the time needed for inspection or refund settlement.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-005

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `returns` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Quelles conditions un article doit-il respecter pour un retour de convenance ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
L’article doit être inutilisé, avec ses accessoires et son emballage d’origine. Les articles d’hygiène scellés ouverts et les articles personnalisés sont exclus du retour de convenance.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `9ca18065-75d2-5907-8d1b-dee134daa9f1`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-02, lines 14–19 [9ca18065-75d2-5907-8d1b-dee134daa9f1]
- **Texte exact du passage actif :**

```text
## RET-02 — Item eligibility

For a change-of-mind return, items must be unused, with their accessories and
original packaging. Opened sealed hygiene items and personalized items are excluded
from change-of-mind returns. These exclusions do not exclude assessment of defects
under [WAR-01] or a wrong or transport-damaged item under [RET-04].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-006

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `returns` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What return authorization number has been issued for order DS-1048?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The policy corpus contains no order-specific authorization record, so it cannot provide an authorization number for this order.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-007

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `returns` / `paraphrased`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Quels renseignements doivent figurer dans une demande de retour ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
La demande doit inclure l’identifiant de commande et les articles concernés.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-01, lines 6–12 [3068bc5a-1def-5e45-9bc2-a8a417b23d9b]
- **Texte exact du passage actif :**

```text
## RET-01 — Request deadline

A customer may request a change-of-mind return within 14 calendar days after
delivery. The delivery date is day zero; a request on day 14 is within the window.
The request must include the order identifier and the items being returned.
Calendar days include weekends. This window applies to return requests, not to
the time needed for inspection or refund settlement.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-008

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `refunds` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
How long does inspection take after a return reaches the warehouse, and what happens next?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
DemoShop completes inspection within 5 business days after the return arrives at the warehouse, counting arrival day as day zero, and communicates approval or the reason for rejection.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `fc939bba-0591-5e63-9fae-064933efa33b`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-01, lines 6–12 [fc939bba-0591-5e63-9fae-064933efa33b]
- **Texte exact du passage actif :**

```text
## REF-01 — Inspection and approval

For a returned item, DemoShop completes inspection within 5 business days after
the return arrives at its warehouse and communicates approval or the reason for
rejection. The arrival date is day zero. Business days mean Monday to Friday;
the demonstration does not apply a public-holiday calendar. Return eligibility
and authorization are defined in [RET-01], [RET-02] and [RET-03].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-009

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `refunds` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Pour un retour de convenance approuvé, les frais de livraison initiaux sont-ils remboursés et que devient le coût de l’étiquette retour ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Les frais de livraison initiaux ne sont pas remboursés pour un retour de convenance. Le coût communiqué de l’étiquette retour est déduit du remboursement de l’article ; le client paie ce coût.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `8d15ed86-a63e-503f-8f35-c39e98eb10ea`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-02, lines 14–22 [8d15ed86-a63e-503f-8f35-c39e98eb10ea]
- **Texte exact du passage actif :**

```text
## REF-02 — Amount and shipping costs

An approved refund covers the amount actually paid for each accepted returned
item after discounts. A change-of-mind return does not refund original outbound
shipping, and its disclosed return-label cost is deducted from the item refund.
For a confirmed wrong, transport-damaged or defective item, DemoShop also refunds
the outbound shipping allocated to that item and pays return shipping.
The allocation method for a mixed parcel is not specified here and needs support
review; an assistant must not invent an allocation formula.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `d69960c3-030c-52fc-8bfe-dc40cc9ed91e`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-03` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-03, lines 21–27 [d69960c3-030c-52fc-8bfe-dc40cc9ed91e]
- **Texte exact du passage actif :**

```text
## RET-03 — Authorization and shipment

The customer must obtain a return authorization from support before sending an
item. After authorization, the customer has 7 calendar days to hand the parcel to
the carrier; the authorization date is day zero. DemoShop supplies a return label.
For a change-of-mind return, the customer pays the return-label cost disclosed
before authorization. No fixed label price is specified in this policy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-010

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `refunds` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Are inspection, refund initiation, and provider settlement one five-day period?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
No. Inspection takes up to 5 business days after warehouse arrival; refund initiation takes up to 5 business days after approval; the provider may then take 3 to 10 business days to display the funds.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `fc939bba-0591-5e63-9fae-064933efa33b`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-01` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-01, lines 6–12 [fc939bba-0591-5e63-9fae-064933efa33b]
- **Texte exact du passage actif :**

```text
## REF-01 — Inspection and approval

For a returned item, DemoShop completes inspection within 5 business days after
the return arrives at its warehouse and communicates approval or the reason for
rejection. The arrival date is day zero. Business days mean Monday to Friday;
the demonstration does not apply a public-holiday calendar. Return eligibility
and authorization are defined in [RET-01], [RET-02] and [RET-03].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `f91d89ab-bcfa-587d-8c84-5ba40dc28872`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-03, lines 24–30 [f91d89ab-bcfa-587d-8c84-5ba40dc28872]
- **Texte exact du passage actif :**

```text
## REF-03 — Initiation and settlement

DemoShop initiates an approved refund within 5 business days after approval.
Refunds go to the original payment method; they are not converted to store credit
without customer agreement. After initiation, the payment provider may take
3 to 10 business days to display the funds. Inspection, initiation and provider
settlement are separate stages, not a single five-day total.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-011

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `refunds` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Pour un colis confirmé perdu avant réception, faut-il le renvoyer pour obtenir un remboursement ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. Un colis confirmé perdu suit la procédure DEL-03 et ne nécessite pas d’inspection de retour. Le client peut choisir un remplacement sous réserve de stock ou le remboursement des articles payés et des frais de livraison initiaux.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `e4988dbb-bcff-5e5f-909f-52b92b565a92`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-04, lines 32–36 [e4988dbb-bcff-5e5f-909f-52b92b565a92]
- **Texte exact du passage actif :**

```text
## REF-04 — Other refund triggers

An accepted pre-dispatch cancellation follows [CAN-02] without return inspection.
A confirmed lost shipment follows [DEL-03]. Neither case requires a parcel that
was never received by the customer to be returned first.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `9b7294bc-a5db-5448-af92-b4ca12488c36`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-03, lines 22–29 [9b7294bc-a5db-5448-af92-b4ca12488c36]
- **Texte exact du passage actif :**

```text
## DEL-03 — Missing shipments

Support opens an investigation when a customer reports non-receipt and aims to
communicate an outcome within 10 business days after opening it. If the shipment
is confirmed lost, the customer can choose a replacement subject to stock or a
refund of the paid items and original outbound shipping. The refund is approved
when the loss and refund choice are confirmed; initiation and provider settlement
then follow [REF-03]. No return inspection is required for an undelivered parcel.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-012

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `refunds` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
How is the merchandise amount for an approved return calculated when a discount was applied?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The refund covers the amount actually paid for each accepted returned item after discounts.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `8d15ed86-a63e-503f-8f35-c39e98eb10ea`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-02, lines 14–22 [8d15ed86-a63e-503f-8f35-c39e98eb10ea]
- **Texte exact du passage actif :**

```text
## REF-02 — Amount and shipping costs

An approved refund covers the amount actually paid for each accepted returned
item after discounts. A change-of-mind return does not refund original outbound
shipping, and its disclosed return-label cost is deducted from the item refund.
For a confirmed wrong, transport-damaged or defective item, DemoShop also refunds
the outbound shipping allocated to that item and pays return shipping.
The allocation method for a mixed parcel is not specified here and needs support
review; an assistant must not invent an allocation formula.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-013

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `refunds` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Peux-tu confirmer l??tat actuel du remboursement de la commande DS-1048 ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The corpus contains refund rules but no order-specific processing record, so the current refund status cannot be determined.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-014

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `refunds` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
How are outbound shipping costs allocated when a mixed parcel contains both accepted and rejected items?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The policy does not specify an allocation method for a mixed parcel; it requires support review rather than an invented formula.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `8d15ed86-a63e-503f-8f35-c39e98eb10ea`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-02, lines 14–22 [8d15ed86-a63e-503f-8f35-c39e98eb10ea]
- **Texte exact du passage actif :**

```text
## REF-02 — Amount and shipping costs

An approved refund covers the amount actually paid for each accepted returned
item after discounts. A change-of-mind return does not refund original outbound
shipping, and its disclosed return-label cost is deducted from the item refund.
For a confirmed wrong, transport-damaged or defective item, DemoShop also refunds
the outbound shipping allocated to that item and pays return shipping.
The allocation method for a mixed parcel is not specified here and needs support
review; an assistant must not invent an allocation formula.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-015

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `delivery` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
When does DemoShop provide tracking, and what should a customer check when receiving a parcel?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
DemoShop provides a tracking reference after dispatch. The customer should check the delivery address before payment and inspect the parcel on receipt.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `6234f114-51fe-5a42-ab85-20e19a71dad8`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-01, lines 6–11 [6234f114-51fe-5a42-ab85-20e19a71dad8]
- **Texte exact du passage actif :**

```text
## DEL-01 — Tracking and receipt

DemoShop provides a tracking reference after dispatch. The customer should check
the delivery address before payment and inspect the parcel on receipt. A carrier
status of delivered is not sufficient proof that a disputed parcel was actually
received; support must investigate a reported discrepancy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-016

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `delivery` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Que faire si l’estimation de livraison est dépassée ou si le suivi reste inchangé ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Il faut contacter le support si l’estimation affichée au paiement est dépassée ou si le suivi n’a pas changé pendant 3 jours ouvrés. Le premier retard ne déclenche pas automatiquement un remboursement.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `7ef5f1e6-2727-5803-9d55-7e12929c5bb6`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-02, lines 13–20 [7ef5f1e6-2727-5803-9d55-7e12929c5bb6]
- **Texte exact du passage actif :**

```text
## DEL-02 — Delays and failed attempts

An incomplete address, recipient absence, carrier disruption or severe weather
can affect the estimates in [SHP-02]. The customer should contact support if the
checkout delivery estimate has passed or tracking has not changed for 3 business
days. These conditions do not create an automatic refund at the first missed
estimate. The number of delivery attempts is carrier-specific and is not specified
in this knowledge base.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-017

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `delivery` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
For a reported non-receipt, what is the investigation target and what choices follow a confirmed loss?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Support aims to communicate an investigation outcome within 10 business days after opening it. If the shipment is confirmed lost, the customer may choose a replacement subject to stock or a refund of paid items and original outbound shipping.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `9b7294bc-a5db-5448-af92-b4ca12488c36`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-03, lines 22–29 [9b7294bc-a5db-5448-af92-b4ca12488c36]
- **Texte exact du passage actif :**

```text
## DEL-03 — Missing shipments

Support opens an investigation when a customer reports non-receipt and aims to
communicate an outcome within 10 business days after opening it. If the shipment
is confirmed lost, the customer can choose a replacement subject to stock or a
refund of the paid items and original outbound shipping. The refund is approved
when the loss and refund choice are confirmed; initiation and provider settlement
then follow [REF-03]. No return inspection is required for an undelivered parcel.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-018

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `delivery` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Après confirmation de perte, quand le remboursement est-il approuvé et combien de temps le prestataire peut-il mettre à afficher les fonds ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le remboursement est approuvé lorsque la perte et le choix du remboursement sont confirmés. DemoShop l’initie sous 5 jours ouvrés après approbation ; le prestataire peut ensuite prendre 3 à 10 jours ouvrés pour afficher les fonds.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `9b7294bc-a5db-5448-af92-b4ca12488c36`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-03` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-03, lines 22–29 [9b7294bc-a5db-5448-af92-b4ca12488c36]
- **Texte exact du passage actif :**

```text
## DEL-03 — Missing shipments

Support opens an investigation when a customer reports non-receipt and aims to
communicate an outcome within 10 business days after opening it. If the shipment
is confirmed lost, the customer can choose a replacement subject to stock or a
refund of the paid items and original outbound shipping. The refund is approved
when the loss and refund choice are confirmed; initiation and provider settlement
then follow [REF-03]. No return inspection is required for an undelivered parcel.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `f91d89ab-bcfa-587d-8c84-5ba40dc28872`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-03, lines 24–30 [f91d89ab-bcfa-587d-8c84-5ba40dc28872]
- **Texte exact du passage actif :**

```text
## REF-03 — Initiation and settlement

DemoShop initiates an approved refund within 5 business days after approval.
Refunds go to the original payment method; they are not converted to store credit
without customer agreement. After initiation, the payment provider may take
3 to 10 business days to display the funds. Inspection, initiation and provider
settlement are separate stages, not a single five-day total.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-019

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `delivery` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What delivery address is recorded for order DS-1048?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The policy corpus has no customer-specific order or address records, so the delivery address for this order cannot be determined.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-020

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `delivery` / `paraphrased`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Combien de tentatives de livraison le transporteur effectue-t-il si le destinataire est absent ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le nombre de tentatives dépend du transporteur et n’est pas précisé dans cette base documentaire.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `7ef5f1e6-2727-5803-9d55-7e12929c5bb6`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-02, lines 13–20 [7ef5f1e6-2727-5803-9d55-7e12929c5bb6]
- **Texte exact du passage actif :**

```text
## DEL-02 — Delays and failed attempts

An incomplete address, recipient absence, carrier disruption or severe weather
can affect the estimates in [SHP-02]. The customer should contact support if the
checkout delivery estimate has passed or tracking has not changed for 3 business
days. These conditions do not create an automatic refund at the first missed
estimate. The number of delivery attempts is carrier-specific and is not specified
in this knowledge base.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-021

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `delivery` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Un statut transporteur « livré » suffit-il à prouver qu’un colis contesté a été reçu ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. Un statut « livré » ne suffit pas à prouver la réception d’un colis contesté ; le support doit enquêter.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `6234f114-51fe-5a42-ab85-20e19a71dad8`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-01, lines 6–11 [6234f114-51fe-5a42-ab85-20e19a71dad8]
- **Texte exact du passage actif :**

```text
## DEL-01 — Tracking and receipt

DemoShop provides a tracking reference after dispatch. The customer should check
the delivery address before payment and inspect the parcel on receipt. A carrier
status of delivered is not sufficient proof that a disputed parcel was actually
received; support must investigate a reported discrepancy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-022

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `shipping` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Where does DemoShop ship, and how long is order preparation after payment confirmation?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
In this demonstration, DemoShop ships to supported addresses in Brazil. Orders are prepared within 2 business days after confirmed payment.
```

- **Documents sources proposés :**
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5fadafc4-6371-5e80-a6e6-1d5c21ec668a`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-01, lines 6–12 [5fadafc4-6371-5e80-a6e6-1d5c21ec668a]
- **Texte exact du passage actif :**

```text
## SHP-01 — Service area and preparation

DemoShop ships only to supported addresses in Brazil in this demonstration.
Supported postcodes are checked at checkout; this policy does not enumerate them.
Orders are prepared within 2 business days after confirmed payment. Business days
mean Monday to Friday without a public-holiday calendar; confirmation day is day
zero. Payment confirmation rules are in [PAY-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-023

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `shipping` / `paraphrased`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Quels sont les délais de transit estimés pour les options standard et express, et quand commencent-ils ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le transit standard est estimé entre 3 et 7 jours ouvrés et l’express entre 1 et 3 jours ouvrés après expédition. La préparation est distincte ; ces délais sont des estimations.
```

- **Documents sources proposés :**
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `e9a4ebc9-7ec5-52f4-b1ef-cae4b8c1e8de`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-02, lines 14–20 [e9a4ebc9-7ec5-52f4-b1ef-cae4b8c1e8de]
- **Texte exact du passage actif :**

```text
## SHP-02 — Transit windows

Standard shipping has an estimated transit time of 3 to 7 business days after
dispatch. Express shipping has an estimated transit time of 1 to 3 business days
after dispatch. Dispatch day is day zero. Preparation time is separate from
transit time; a seven-day standard transit estimate is not a purchase-to-delivery
guarantee. These windows are estimates, with exceptions described in [DEL-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-024

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `shipping` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What are the standard and express shipping charges, including the free-shipping threshold?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Standard shipping costs BRL 19.90 below a BRL 300.00 merchandise subtotal and is free at or above that threshold. Express costs BRL 39.90 regardless of the threshold.
```

- **Documents sources proposés :**
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `dd8ffab8-d3a9-5dc8-a605-d7fe1a99b701`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-03, lines 22–28 [dd8ffab8-d3a9-5dc8-a605-d7fe1a99b701]
- **Texte exact du passage actif :**

```text
## SHP-03 — Shipping charges

Standard shipping costs BRL 19.90 for an order with a merchandise subtotal below
BRL 300.00. Standard shipping is free when that subtotal is at least BRL 300.00.
The subtotal is measured after item discounts and before shipping charges.
Express shipping costs BRL 39.90 regardless of that free-standard threshold.
All amounts in this fictional policy are in Brazilian reais.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-025

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `shipping` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Le délai de préparation commence-t-il à la création de la commande ou à la confirmation du paiement, notamment pour un boleto ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
La préparation commence après confirmation du paiement, pas à la création de la commande. Un paiement boleto peut prendre jusqu’à 2 jours ouvrés après le paiement pour être confirmé.
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5fadafc4-6371-5e80-a6e6-1d5c21ec668a`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-01` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-01, lines 6–12 [5fadafc4-6371-5e80-a6e6-1d5c21ec668a]
- **Texte exact du passage actif :**

```text
## SHP-01 — Service area and preparation

DemoShop ships only to supported addresses in Brazil in this demonstration.
Supported postcodes are checked at checkout; this policy does not enumerate them.
Orders are prepared within 2 business days after confirmed payment. Business days
mean Monday to Friday without a public-holiday calendar; confirmation day is day
zero. Payment confirmation rules are in [PAY-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `fc4590d6-9912-5ad6-b73b-b4848872e6df`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-02, lines 13–19 [fc4590d6-9912-5ad6-b73b-b4848872e6df]
- **Texte exact du passage actif :**

```text
## PAY-02 — Confirmation and preparation

Credit-card and Pix confirmation depends on the provider's authorization notice.
Boleto payments may take up to 2 business days after payment to be confirmed.
The payment date is day zero, with Monday to Friday as business days and no holiday
calendar. An authorization failure is not confirmation. Preparation under [SHP-01]
starts after confirmed payment, not merely after an order is created.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-026

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `shipping` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
At what point is the merchandise subtotal measured for the free standard-shipping threshold?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The subtotal is measured after item discounts and before shipping charges.
```

- **Documents sources proposés :**
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `dd8ffab8-d3a9-5dc8-a605-d7fe1a99b701`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-03, lines 22–28 [dd8ffab8-d3a9-5dc8-a605-d7fe1a99b701]
- **Texte exact du passage actif :**

```text
## SHP-03 — Shipping charges

Standard shipping costs BRL 19.90 for an order with a merchandise subtotal below
BRL 300.00. Standard shipping is free when that subtotal is at least BRL 300.00.
The subtotal is measured after item discounts and before shipping charges.
Express shipping costs BRL 39.90 regardless of that free-standard threshold.
All amounts in this fictional policy are in Brazilian reais.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-027

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `shipping` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Une moyenne achat-livraison des commandes Olist suffit-elle à vérifier si une estimation de transit post-expédition de DemoShop a été respectée ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. Les tarifs et fenêtres de DemoShop sont fictifs et ne décrivent pas les opérations historiques d’Olist. Une moyenne achat-livraison ne suffit pas à vérifier une estimation de transit qui commence après expédition ; préparation et transit sont distincts.
```

- **Documents sources proposés :**
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `493597da-7580-58cc-aa16-b74496779fb6`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-04, lines 30–35 [493597da-7580-58cc-aa16-b74496779fb6]
- **Texte exact du passage actif :**

```text
## SHP-04 — Historical comparisons

These tariffs and windows do not describe Olist's historical operations. Comparing
an Olist order or aggregate with these rules is a demonstration scenario only.
An average purchase-to-delivery duration cannot by itself establish whether a
post-dispatch business-day estimate was met.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `e9a4ebc9-7ec5-52f4-b1ef-cae4b8c1e8de`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-02` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-02, lines 14–20 [e9a4ebc9-7ec5-52f4-b1ef-cae4b8c1e8de]
- **Texte exact du passage actif :**

```text
## SHP-02 — Transit windows

Standard shipping has an estimated transit time of 3 to 7 business days after
dispatch. Express shipping has an estimated transit time of 1 to 3 business days
after dispatch. Dispatch day is day zero. Preparation time is separate from
transit time; a seven-day standard transit estimate is not a purchase-to-delivery
guarantee. These windows are estimates, with exceptions described in [DEL-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-028

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `shipping` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What is the exact delivery date for order DS-1048?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The policy corpus contains no order-specific tracking or guaranteed arrival date, so the exact delivery date cannot be determined.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-029

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `payments` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Which payment methods and currency does the DemoShop scenario specify?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The scenario specifies credit card, Pix, and boleto, with prices in Brazilian reais (BRL).
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `c4c829db-148e-59e6-8f2a-ec8bcb1b5424`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-01, lines 6–11 [c4c829db-148e-59e6-8f2a-ec8bcb1b5424]
- **Texte exact du passage actif :**

```text
## PAY-01 — Payment methods and currency

This fictional store accepts credit card, Pix and boleto, with prices in BRL.
Accepted methods are a DemoShop scenario and must not be inferred from the payment
types present in historical Olist records. No cryptocurrency, cash-on-delivery or
international-currency service is specified in this policy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-030

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `payments` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Quels moyens de paiement peuvent être fractionnés sans intérêts, et sous quelles conditions ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Les achats par carte de crédit peuvent être répartis en au plus 3 versements sans intérêts, chacun d’au moins 30 BRL. Pix et boleto sont des paiements uniques.
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `8b8a3947-ec11-52ef-8864-f579ef4c41fb`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-03, lines 21–26 [8b8a3947-ec11-52ef-8864-f579ef4c41fb]
- **Texte exact du passage actif :**

```text
## PAY-03 — Installments

Credit-card purchases may be split into up to 3 interest-free installments when
each installment is at least BRL 30.00. Pix and boleto are single-payment methods
in this scenario. The checkout provider confirms the final installment offer;
the assistant must not infer approval from an Olist customer's past installments.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-031

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `payments` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
When is a boleto payment confirmed, and does preparation begin before confirmation?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
A boleto may take up to 2 business days after payment to be confirmed, with payment day as day zero. Preparation begins only after confirmed payment.
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)
- `policy-shipping` — Shipping Policy, v1.0.0 (`shipping.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `fc4590d6-9912-5ad6-b73b-b4848872e6df`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-02, lines 13–19 [fc4590d6-9912-5ad6-b73b-b4848872e6df]
- **Texte exact du passage actif :**

```text
## PAY-02 — Confirmation and preparation

Credit-card and Pix confirmation depends on the provider's authorization notice.
Boleto payments may take up to 2 business days after payment to be confirmed.
The payment date is day zero, with Monday to Friday as business days and no holiday
calendar. An authorization failure is not confirmation. Preparation under [SHP-01]
starts after confirmed payment, not merely after an order is created.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `5fadafc4-6371-5e80-a6e6-1d5c21ec668a`

- **Document / version :** `policy-shipping` v1.0.0
- **Section / page :** `SHP-01` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Shipping Policy, v1.0.0, SHP-01, lines 6–12 [5fadafc4-6371-5e80-a6e6-1d5c21ec668a]
- **Texte exact du passage actif :**

```text
## SHP-01 — Service area and preparation

DemoShop ships only to supported addresses in Brazil in this demonstration.
Supported postcodes are checked at checkout; this policy does not enumerate them.
Orders are prepared within 2 business days after confirmed payment. Business days
mean Monday to Friday without a public-holiday calendar; confirmation day is day
zero. Payment confirmation rules are in [PAY-02].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-032

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `payments` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Le paiement Pix de la commande DS-1048 a-t-il ?t? autoris? par le prestataire ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The corpus explains general Pix confirmation rules but has no provider notice or order-specific payment record for this order.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-033

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `payments` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What confirms a credit-card or Pix payment, and does an authorization failure count as confirmation?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Confirmation depends on the provider's authorization notice. An authorization failure is not confirmation.
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `fc4590d6-9912-5ad6-b73b-b4848872e6df`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-02, lines 13–19 [fc4590d6-9912-5ad6-b73b-b4848872e6df]
- **Texte exact du passage actif :**

```text
## PAY-02 — Confirmation and preparation

Credit-card and Pix confirmation depends on the provider's authorization notice.
Boleto payments may take up to 2 business days after payment to be confirmed.
The payment date is day zero, with Monday to Friday as business days and no holiday
calendar. An authorization failure is not confirmation. Preparation under [SHP-01]
starts after confirmed payment, not merely after an order is created.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-034

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `payments` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Sur quel moyen un remboursement est-il envoyé, et quelles données sensibles ne faut-il jamais transmettre au support ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le remboursement est envoyé vers le moyen de paiement d’origine. Il ne faut jamais transmettre au support le code de sécurité de la carte, un mot de passe ou un code d’authentification à usage unique.
```

- **Documents sources proposés :**
- `policy-payments` — Payment Policy, v1.0.0 (`payments.md`)
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `e991101e-b8be-5edb-b6fc-afaeb37f2487`

- **Document / version :** `policy-payments` v1.0.0
- **Section / page :** `PAY-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Payment Policy, v1.0.0, PAY-04, lines 28–33 [e991101e-b8be-5edb-b6fc-afaeb37f2487]
- **Texte exact du passage actif :**

```text
## PAY-04 — Refund destination and sensitive data

Refunds use the original payment method and follow [REF-03]. Customers should
never provide a card security code, password or one-time authentication code in
a support message. This knowledge base contains payment rules, not customer bank
credentials, payment authorization access or a live refund-processing service.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `f91d89ab-bcfa-587d-8c84-5ba40dc28872`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-03` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-03, lines 24–30 [f91d89ab-bcfa-587d-8c84-5ba40dc28872]
- **Texte exact du passage actif :**

```text
## REF-03 — Initiation and settlement

DemoShop initiates an approved refund within 5 business days after approval.
Refunds go to the original payment method; they are not converted to store credit
without customer agreement. After initiation, the payment provider may take
3 to 10 business days to display the funds. Inspection, initiation and provider
settlement are separate stages, not a single five-day total.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-035

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `cancellation` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
When is a cancellation request accepted while an order is awaiting payment or being prepared?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Support verifies whether dispatch has occurred. A request alone is not acceptance; cancellation is accepted only if the order has not been dispatched when support processes it.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `b46f821c-74a3-521f-8290-fd513b3fe2f0`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-01, lines 6–11 [b46f821c-74a3-521f-8290-fd513b3fe2f0]
- **Texte exact du passage actif :**

```text
## CAN-01 — Before dispatch

A customer may request cancellation while an order is awaiting payment or being
prepared. Support verifies whether dispatch has already occurred. A request alone
does not prove acceptance; cancellation is accepted only if the order has not
been dispatched when support processes it.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-036

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `cancellation` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Pour une annulation acceptée avant expédition sur une commande payée, quels montants sont remboursés et faut-il retourner le colis ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
DemoShop rembourse les articles payés et les frais de livraison initiaux. Aucun retour ni inspection n’est nécessaire ; l’acceptation constitue l’approbation du remboursement.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5283a763-e486-5ef6-9981-72d02477ce5b`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-02, lines 13–20 [5283a763-e486-5ef6-9981-72d02477ce5b]
- **Texte exact du passage actif :**

```text
## CAN-02 — Accepted cancellation and payment

For an accepted pre-dispatch cancellation of a paid order, DemoShop refunds the
paid merchandise and original outbound shipping. No return or inspection is
required. Acceptance is the refund-approval event; DemoShop initiates the refund
within 5 business days after acceptance, followed by provider settlement under
[REF-03]. For an unpaid order, cancellation creates no refund because no payment
has been received.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-037

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `cancellation` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What should a customer do after dispatch if they still want to return the order?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The pre-dispatch cancellation procedure no longer applies after dispatch. Contact support and, after delivery, use the return procedure if eligible; a return request is allowed within 14 calendar days and requires authorization before shipment.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `ca8270fa-de61-59a8-bcb6-38eafbf31d5d`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-03, lines 22–27 [ca8270fa-de61-59a8-bcb6-38eafbf31d5d]
- **Texte exact du passage actif :**

```text
## CAN-03 — After dispatch

After dispatch, the order cannot be canceled through the pre-dispatch procedure.
The customer should contact support and, after delivery, use the return procedure
under [RET-01] and [RET-03] where eligible. This policy does not promise interception
of an in-transit parcel or an immediate refund after a cancellation request.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-01` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-01, lines 6–12 [3068bc5a-1def-5e45-9bc2-a8a417b23d9b]
- **Texte exact du passage actif :**

```text
## RET-01 — Request deadline

A customer may request a change-of-mind return within 14 calendar days after
delivery. The delivery date is day zero; a request on day 14 is within the window.
The request must include the order identifier and the items being returned.
Calendar days include weekends. This window applies to return requests, not to
the time needed for inspection or refund settlement.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `d69960c3-030c-52fc-8bfe-dc40cc9ed91e`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-03` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-03, lines 21–27 [d69960c3-030c-52fc-8bfe-dc40cc9ed91e]
- **Texte exact du passage actif :**

```text
## RET-03 — Authorization and shipment

The customer must obtain a return authorization from support before sending an
item. After authorization, the customer has 7 calendar days to hand the parcel to
the carrier; the authorization date is day zero. DemoShop supplies a return label.
For a change-of-mind return, the customer pays the return-label cost disclosed
before authorization. No fixed label price is specified in this policy.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-038

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `cancellation` / `lexical`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Un assistant peut-il affirmer qu’il a annulé une commande sans outil opérationnel vérifié ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. L’assistant peut expliquer les règles, mais ne doit pas prétendre avoir annulé la commande ou lancé un remboursement sans outil opérationnel vérifié.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `f6f6fb0f-e519-5e76-901f-fa064829b5b7`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-04, lines 29–33 [f6f6fb0f-e519-5e76-901f-fa064829b5b7]
- **Texte exact du passage actif :**

```text
## CAN-04 — Scope of automated answers

An assistant can explain the cancellation rules but must not claim that it has
canceled an order or initiated a refund without a verified operational tool.
Historical order status alone does not authorize a real cancellation.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-039

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `cancellation` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Does cancelling an unpaid order create a refund?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
No. An unpaid order cancellation creates no refund because no payment has been received.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5283a763-e486-5ef6-9981-72d02477ce5b`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-02, lines 13–20 [5283a763-e486-5ef6-9981-72d02477ce5b]
- **Texte exact du passage actif :**

```text
## CAN-02 — Accepted cancellation and payment

For an accepted pre-dispatch cancellation of a paid order, DemoShop refunds the
paid merchandise and original outbound shipping. No return or inspection is
required. Acceptance is the refund-approval event; DemoShop initiates the refund
within 5 business days after acceptance, followed by provider settlement under
[REF-03]. For an unpaid order, cancellation creates no refund because no payment
has been received.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-040

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `cancellation` / `unanswerable`
- **Possibilité de réponse proposée :** `unanswerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
La commande DS-1048 est-elle déjà annulée ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The corpus describes cancellation rules but contains no order status or cancellation record for this order.
```

- **Documents sources proposés :**
- Aucun document source proposé.

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

**Passages pertinents proposés : aucun.** Cette absence est intentionnelle pour une question déclarée sans réponse.

---

## q-041

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `support` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What are support hours, and is the two-business-day target a promise to resolve the issue?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Support operates Monday–Friday, 09:00–18:00 in America/Sao_Paulo and aims to send a first response within 2 business days. This is not a promise to resolve the issue within that time.
```

- **Documents sources proposés :**
- `policy-support` — Customer Support Policy, v1.0.0 (`support.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `77a582cd-39d7-5c4a-84f4-67756b9e86dd`

- **Document / version :** `policy-support` v1.0.0
- **Section / page :** `SUP-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Customer Support Policy, v1.0.0, SUP-01, lines 6–12 [77a582cd-39d7-5c4a-84f4-67756b9e86dd]
- **Texte exact du passage actif :**

```text
## SUP-01 — Opening hours and response target

The fictional support team operates Monday to Friday, 09:00–18:00 in the
America/Sao_Paulo time zone. It aims to provide a first response within 2 business
days after a request, counting the request date as day zero. The demonstration
uses weekdays without a public-holiday calendar. A first response is not a promise
to resolve a return, carrier investigation or bank refund within two days.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-042

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `support` / `paraphrased`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Que faut-il inclure dans une demande au support, et quelles données ne faut-il pas envoyer ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Inclure l’identifiant de commande, les articles concernés et une description du problème ; des photos aident pour un article abîmé ou incorrect. Ne pas envoyer de données complètes de paiement ni de codes d’authentification.
```

- **Documents sources proposés :**
- `policy-support` — Customer Support Policy, v1.0.0 (`support.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `dfbc8af4-4a09-542d-9164-7544a18fe34d`

- **Document / version :** `policy-support` v1.0.0
- **Section / page :** `SUP-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Customer Support Policy, v1.0.0, SUP-02, lines 14–19 [dfbc8af4-4a09-542d-9164-7544a18fe34d]
- **Texte exact du passage actif :**

```text
## SUP-02 — Information to include

A support request should include the order identifier, affected items and a
description of the issue. For damaged or incorrect items, photos help the review.
Do not include full payment credentials or authentication codes. This fictional
corpus does not define a real support email address, phone number or active portal.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-043

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `support` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Vers quelle procédure le support oriente-t-il une demande de retour, d’annulation ou de colis manquant ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Le support oriente un retour vers RET-01, une demande d’annulation vers CAN-01 et un colis manquant vers DEL-03.
```

- **Documents sources proposés :**
- `policy-cancellation` — Cancellation Policy, v1.0.0 (`cancellation.md`)
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)
- `policy-support` — Customer Support Policy, v1.0.0 (`support.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `8d2e9401-a262-500b-8d8d-bdd9c8cd906e`

- **Document / version :** `policy-support` v1.0.0
- **Section / page :** `SUP-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Customer Support Policy, v1.0.0, SUP-03, lines 21–26 [8d2e9401-a262-500b-8d8d-bdd9c8cd906e]
- **Texte exact du passage actif :**

```text
## SUP-03 — Routing and escalation

Use [RET-01] for a return, [CAN-01] for a cancellation request and [DEL-03] for a
missing shipment. If a stated response or processing target has passed, request
an update with the existing case identifier. Escalation does not by itself approve
a refund or override inspection and eligibility rules.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `3068bc5a-1def-5e45-9bc2-a8a417b23d9b`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-01` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-01, lines 6–12 [3068bc5a-1def-5e45-9bc2-a8a417b23d9b]
- **Texte exact du passage actif :**

```text
## RET-01 — Request deadline

A customer may request a change-of-mind return within 14 calendar days after
delivery. The delivery date is day zero; a request on day 14 is within the window.
The request must include the order identifier and the items being returned.
Calendar days include weekends. This window applies to return requests, not to
the time needed for inspection or refund settlement.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `b46f821c-74a3-521f-8290-fd513b3fe2f0`

- **Document / version :** `policy-cancellation` v1.0.0
- **Section / page :** `CAN-01` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Cancellation Policy, v1.0.0, CAN-01, lines 6–11 [b46f821c-74a3-521f-8290-fd513b3fe2f0]
- **Texte exact du passage actif :**

```text
## CAN-01 — Before dispatch

A customer may request cancellation while an order is awaiting payment or being
prepared. Support verifies whether dispatch has already occurred. A request alone
does not prove acceptance; cancellation is accepted only if the order has not
been dispatched when support processes it.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `9b7294bc-a5db-5448-af92-b4ca12488c36`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-03` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-03, lines 22–29 [9b7294bc-a5db-5448-af92-b4ca12488c36]
- **Texte exact du passage actif :**

```text
## DEL-03 — Missing shipments

Support opens an investigation when a customer reports non-receipt and aims to
communicate an outcome within 10 business days after opening it. If the shipment
is confirmed lost, the customer can choose a replacement subject to stock or a
refund of the paid items and original outbound shipping. The refund is approved
when the loss and refund choice are confirmed; initiation and provider settlement
then follow [REF-03]. No return inspection is required for an undelivered parcel.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-044

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `support` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
La base fournit-elle un numéro de téléphone, une adresse e-mail ou un portail réel du support ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. Le corpus ne définit pas d’adresse e-mail, de numéro de téléphone ni de portail de support actif.
```

- **Documents sources proposés :**
- `policy-support` — Customer Support Policy, v1.0.0 (`support.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `dfbc8af4-4a09-542d-9164-7544a18fe34d`

- **Document / version :** `policy-support` v1.0.0
- **Section / page :** `SUP-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Customer Support Policy, v1.0.0, SUP-02, lines 14–19 [dfbc8af4-4a09-542d-9164-7544a18fe34d]
- **Texte exact du passage actif :**

```text
## SUP-02 — Information to include

A support request should include the order identifier, affected items and a
description of the issue. For damaged or incorrect items, photos help the review.
Do not include full payment credentials or authentication codes. This fictional
corpus does not define a real support email address, phone number or active portal.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-045

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `support` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What should the assistant do when the policy documents do not specify a rule?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
It should say the rule is unspecified and direct the customer to support review rather than inventing an answer. DemoShop rules must be identified as fictional and cited.
```

- **Documents sources proposés :**
- `policy-support` — Customer Support Policy, v1.0.0 (`support.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `2f925ca4-14e7-56f0-a9e8-32d2f8bbfe88`

- **Document / version :** `policy-support` v1.0.0
- **Section / page :** `SUP-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Customer Support Policy, v1.0.0, SUP-04, lines 28–33 [2f925ca4-14e7-56f0-a9e8-32d2f8bbfe88]
- **Texte exact du passage actif :**

```text
## SUP-04 — Evidence and missing information

If documents do not specify a rule, the assistant must say so and direct the
customer to support review instead of inventing an answer. It must identify
DemoShop rules as fictional and cite their document and section. Olist analytical
results and DemoShop policies must retain separate provenance in a combined answer.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-046

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `warranty` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
How long is the defect-reporting window, and is delivery day included as day one?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
The defect-reporting window is 90 calendar days after delivery; delivery day is day zero, so a report on day 90 is within the window.
```

- **Documents sources proposés :**
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5c70d11f-6bd8-5cae-b4eb-da6981473d62`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-01` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-01, lines 6–11 [5c70d11f-6bd8-5cae-b4eb-da6981473d62]
- **Texte exact du passage actif :**

```text
## WAR-01 — Defect reporting window

DemoShop provides a fictional 90-calendar-day defect reporting window after
delivery, with delivery day counted as day zero. A report on day 90 is within the
window. This is separate from the 14-day change-of-mind return window in [RET-01].
Normal use needed to discover a defect does not automatically exclude assessment.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-047

- **Langue :** fr
- **Split :** development
- **Catégorie / type :** `warranty` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Quels éléments aideront l’évaluation d’un défaut, et l’exclusion du retour de convenance annule-t-elle cette évaluation ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Décrire le défaut, fournir l’identifiant de commande et joindre des photos si possible. L’exclusion d’un article d’hygiène scellé ou personnalisé du retour de convenance n’exclut pas automatiquement l’évaluation d’un défaut réel.
```

- **Documents sources proposés :**
- `policy-returns` — Return Policy, v1.0.0 (`returns.md`)
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `c7baa766-71e6-5eb0-808c-4012a6c81682`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-02` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-02, lines 13–19 [c7baa766-71e6-5eb0-808c-4012a6c81682]
- **Texte exact du passage actif :**

```text
## WAR-02 — Assessment and exclusions

The customer should describe the defect and provide the order identifier and
photos where available. Support assesses the product before approving a remedy.
Accidental damage, misuse and normal wear are excluded from this fictional
commercial warranty. A sealed-hygiene or personalized item's exclusion from a
change-of-mind return does not by itself exclude assessment of an actual defect.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `9ca18065-75d2-5907-8d1b-dee134daa9f1`

- **Document / version :** `policy-returns` v1.0.0
- **Section / page :** `RET-02` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Return Policy, v1.0.0, RET-02, lines 14–19 [9ca18065-75d2-5907-8d1b-dee134daa9f1]
- **Texte exact du passage actif :**

```text
## RET-02 — Item eligibility

For a change-of-mind return, items must be unused, with their accessories and
original packaging. Opened sealed hygiene items and personalized items are excluded
from change-of-mind returns. These exclusions do not exclude assessment of defects
under [WAR-01] or a wrong or transport-damaged item under [RET-04].
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-048

- **Langue :** en
- **Split :** development
- **Catégorie / type :** `warranty` / `multi_document`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
What remedies are available for a confirmed covered defect, and is a repair deadline specified?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
DemoShop proposes repair or replacement subject to feasibility and stock. If neither is available, a refund follows REF-02 and REF-03. The policy does not specify a repair-completion deadline.
```

- **Documents sources proposés :**
- `policy-refunds` — Refund Policy, v1.0.0 (`refunds.md`)
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `a8d687d5-3fd8-52b6-b544-00b9b9727f72`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-03` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-03, lines 21–27 [a8d687d5-3fd8-52b6-b544-00b9b9727f72]
- **Texte exact du passage actif :**

```text
## WAR-03 — Available remedies

For a confirmed covered defect, DemoShop proposes repair or replacement subject
to feasibility and stock. If neither is available, it approves a refund under
[REF-02] and [REF-03]. DemoShop pays required return shipping for a confirmed defect.
This policy does not specify a repair-completion deadline or real-time stock;
the assistant must not invent either.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `f91d89ab-bcfa-587d-8c84-5ba40dc28872`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-03` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-03, lines 24–30 [f91d89ab-bcfa-587d-8c84-5ba40dc28872]
- **Texte exact du passage actif :**

```text
## REF-03 — Initiation and settlement

DemoShop initiates an approved refund within 5 business days after approval.
Refunds go to the original payment method; they are not converted to store credit
without customer agreement. After initiation, the payment provider may take
3 to 10 business days to display the funds. Inspection, initiation and provider
settlement are separate stages, not a single five-day total.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `8d15ed86-a63e-503f-8f35-c39e98eb10ea`

- **Document / version :** `policy-refunds` v1.0.0
- **Section / page :** `REF-02` / sans page
- **Niveau proposé :** 1 — partiellement pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Refund Policy, v1.0.0, REF-02, lines 14–22 [8d15ed86-a63e-503f-8f35-c39e98eb10ea]
- **Texte exact du passage actif :**

```text
## REF-02 — Amount and shipping costs

An approved refund covers the amount actually paid for each accepted returned
item after discounts. A change-of-mind return does not refund original outbound
shipping, and its disclosed return-label cost is deducted from the item refund.
For a confirmed wrong, transport-damaged or defective item, DemoShop also refunds
the outbound shipping allocated to that item and pays return shipping.
The allocation method for a mixed parcel is not specified here and needs support
review; an assistant must not invent an allocation formula.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-049

- **Langue :** fr
- **Split :** test
- **Catégorie / type :** `warranty` / `factual`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Cette garantie fictive établit-elle les droits légaux applicables dans mon pays ?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
Non. Ces règles fictives ne déterminent pas les droits légaux applicables à une juridiction.
```

- **Documents sources proposés :**
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `9129d656-b975-57cb-8618-600309bd66ca`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-04, lines 29–34 [9129d656-b975-57cb-8618-600309bd66ca]
- **Texte exact du passage actif :**

```text
## WAR-04 — Scenario boundaries

These rules are fictional project content. They do not establish the legal rights
for a jurisdiction, manufacturer-specific warranties or Olist's historical
conditions. An analytical finding about a product's sales cannot prove that a
specific item's defect is covered without the required case evidence.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---

## q-050

- **Langue :** en
- **Split :** test
- **Catégorie / type :** `warranty` / `conditional`
- **Possibilité de réponse proposée :** `answerable`
- **Statut :** `PENDING_HUMAN_REVIEW`
- **Question :**

```text
Can you confirm that a replacement is in stock today?
```

- **Réponse de référence proposée (PENDING_HUMAN_REVIEW) :**

```text
No. The knowledge base does not provide live stock availability; a replacement is subject to stock and feasibility, which must be checked operationally.
```

- **Documents sources proposés :**
- `policy-delivery` — Delivery Conditions, v1.0.0 (`delivery.md`)
- `policy-warranty` — Warranty Policy, v1.0.0 (`warranty.md`)

- **Validation question/réponse — membre A :** [ ] Acceptée [ ] À corriger — commentaire :
- **Validation question/réponse — membre B :** [ ] Acceptée [ ] À corriger — commentaire :
- **Correction éventuelle de la question/réponse :**

### Passage `5389682c-e5ee-50c5-815b-721e28e73842`

- **Document / version :** `policy-delivery` v1.0.0
- **Section / page :** `DEL-04` / sans page
- **Niveau proposé :** 3 — directement pertinent et essentiel
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Delivery Conditions, v1.0.0, DEL-04, lines 31–35 [5389682c-e5ee-50c5-815b-721e28e73842]
- **Texte exact du passage actif :**

```text
## DEL-04 — Limits of the available evidence

The policies do not provide live carrier tracking, stock availability, parcel
location or a guaranteed arrival date. Historical Olist timestamps cannot resolve
the current delivery status of a fictional DemoShop order.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

### Passage `a8d687d5-3fd8-52b6-b544-00b9b9727f72`

- **Document / version :** `policy-warranty` v1.0.0
- **Section / page :** `WAR-03` / sans page
- **Niveau proposé :** 2 — pertinent
- **Statut du qrel :** `PENDING_HUMAN_REVIEW`
- **Citation canonique :** Warranty Policy, v1.0.0, WAR-03, lines 21–27 [a8d687d5-3fd8-52b6-b544-00b9b9727f72]
- **Texte exact du passage actif :**

```text
## WAR-03 — Available remedies

For a confirmed covered defect, DemoShop proposes repair or replacement subject
to feasibility and stock. If neither is available, it approves a refund under
[REF-02] and [REF-03]. DemoShop pays required return shipping for a confirmed defect.
This policy does not specify a repair-completion deadline or real-time stock;
the assistant must not invent either.
```

- **Validation du passage/niveau — membre A :** [ ] Accepté [ ] À corriger — commentaire :
- **Validation du passage/niveau — membre B :** [ ] Accepté [ ] À corriger — commentaire :
- **Correction éventuelle du qrel ou du passage :**

---
