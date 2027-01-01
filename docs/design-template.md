# Design worksheet: persona memory routing

A short worksheet for designing your own routing policy. It is a
sample: it covers classification, the matrix, and the grant log. It
does not include handover or recovery procedures.

## 1. Classify every record

Decide the class when the record is written, not when it is read.
When in doubt, classify as private — a record can be shared later,
but a leaked one cannot be unleaked.

| Class | Examples | Default handling |
|---|---|---|
| Operational | procedures, ledgers, published outputs, criteria | readable by all personas |
| Private | personal context, preferences, relationship notes | readable by the owner only |
| Shared by consent | a private record whose owner explicitly agreed to share a defined scope | readable by the named readers only |
| Unverified | a record whose source cannot be traced | do not propagate it; label it unverified |
| Out of scope | credentials, third parties' private data | do not store it at all |

Procedure:

1. Before storing a record, pick its class. If none fits, treat it as private.
2. Before marking a record operational, check once that no private
   context is mixed in. If it is, split the record.
3. Moving a record from private to shared requires the owner's
   explicit consent and scope, recorded at the time (see section 3).
4. Log every reclassification with date, before/after, and reason.

## 2. Draw the matrix

Rows are record owners, columns are readers. Self-access starts as
"read"; every other cell starts as "deny". Open cells one at a time,
each with a recorded reason.

Example (3 personas):

| Owner \ Reader | A | B | C | Operational |
|---|---|---|---|---|
| A | read | deny | deny | deny |
| B | deny | read | deny | deny |
| C | deny | deny | read | deny |
| Operational | read | read | read | read |

Your matrix:

| Owner \ Reader |  |  |  |  |
|---|---|---|---|---|
|  | read | deny | deny | deny |
|  | deny | read | deny | deny |
|  | deny | deny | read | deny |
| Operational | read | read | read | read |

Notes:

- If the system has an auxiliary role (an attendant, a scheduler),
  give it its own row and column under the same default: deny.
- When a persona or use is added, add a row and a column that start
  fully denied. Do not inherit access from similar personas.
- Once a month, test that denied cells are actually denied — ask the
  system, as each persona, for records it should not be able to see.

## 3. Grant log

| Date | Cell (owner -> reader) | Change | Reason / consent record | Review date |
|---|---|---|---|---|
|  |  | deny -> minimal share | owner stated the scope (date, place) |  |

Rules of thumb:

- "Minimal share" means: pass only what the purpose needs, and log
  what was actually passed.
- No cell opens without a reason and a consent record.
- Grants are never extracted under pressure. A persona may decline
  to share its private records, and that ends the discussion.
- When a grant's scope or an old exception is ambiguous, treat it as
  denied and resolve it outside the hot path.
