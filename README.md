# Memory Router

Access control for AI persona memory: **filter before you hand anything to the model.**

## What

A small reference implementation (Python standard library only) of a
memory filter for multi-persona and multi-agent systems. Every memory
record has an owner and a class — private or shared. Every persona has
explicit permissions, expressed as an owner × reader matrix plus
per-record grants from the owner. The model only ever receives the
records that pass the filter.

## Why

Most setups do the opposite: they hand the model everything and ask it
to keep the private parts to itself. That fails quietly, and you find
out afterwards. Memory Router takes the other approach — deny by
default, filter before matching, and treat "never sent" as the only
reliable form of "never leaked".

```
                 search / recall request
                          |
              +-----------v-----------+
              |      Memory Router    |  deny by default
              |  owner x reader matrix|
              +-----------+-----------+
                  visible records only
                          |
                     +----v----+
                     |  Model  |
                     +---------+
```

## Quick start

```bash
python -m unittest -v   # run the tests
```

```python
from memory_router import MemoryRouter

router = MemoryRouter.from_example("examples/access_matrix.example.json")
router.put("archivist", "rel-2027-01", "release notes for the January drop")
router.put("scout", "field-log", "field observations", shared=True)

visible = router.visible_records(persona_id="archivist", query="release notes")
# Only records the archivist is allowed to see are returned.
# Pass `visible` to your model — nothing else.
```

## What is in this repository

- `memory_router.py` — the reference implementation
- `test_memory_router.py` — unit tests for the deny-by-default behavior,
  including the filter-before-matching property
- `examples/access_matrix.example.json` — a fictional 3-persona example
  matrix (an archivist, a scout, and a mediator)
- `docs/design-template.md` — a short design worksheet: how to classify
  records, draw the matrix, and log grants

## How it works

- **Private by default.** A record is private unless it is stored as a
  shared (operational) record. Private records are readable by their
  owner, by readers the matrix allows, and by readers the owner has
  granted that specific record to — nobody else.
- **Shared means operational.** Work records (procedures, ledgers,
  published outputs) are stored with `shared=True` and are readable by
  every persona. Keep private context out of them.
- **Grants belong to the owner.** Only a record's owner can grant or
  revoke access to it, per record. Matrix grants are set in the policy
  file and open one owner's records to one reader.
- **Filter before matching.** Search applies authorization first, then
  matches content. A matching-but-forbidden record returns nothing —
  not even a redacted hint that it exists.
- **The caller authenticates.** The router trusts the persona ID it is
  given. Verifying who is asking is your system's job, upstream.

## What it does not do

- It is a **reference implementation**: in-memory, no persistent
  storage, no authentication, no process isolation. It demonstrates the
  filtering pattern; it is not a security boundary against code running
  in the same process.
- It does not classify records for you. Deciding what counts as
  "private" is a policy choice; the worksheet helps you write it down,
  the router only enforces it.
- It does not resolve ambiguous old grants or emergency exceptions.
  When in doubt, it fails closed: deny, and sort it out outside the
  hot path.

## Why deny-by-default

Defaults are the policy, whether you chose them or not. In the
operations this pattern was generalized from, the matrix started at
"self only" for every pair and opened up one grant at a time — and
nearly every memory incident traced back to an allow-by-default
default somewhere upstream. Starting closed and opening deliberately
is slower. It is also the only version that has worked.

## Scope of this publication

This repository publishes a generalized method only. The personas in
the example are fictional roles invented for this sample; no real
persona data, real access matrix, or internal records from our
operations are included. Our studio name and characters are not
covered by the code license below.

## Full template

A longer design template — full classification worksheets, a
full-size matrix example, and handover/recovery procedures — is
available on BOOTH (Japanese):

https://kotonoha03.booth.pm/

## License

Code: MIT License (see `LICENSE`).
Documentation: CC BY 4.0.
Both are drafts until the repository goes public; the final license
texts are confirmed at publication.

## About

Kotonoha-sou is a small studio that operates a 24-persona AI collective
day to day. This is one generalized pattern from that work, shared
as-is, with no guaranteed results.
