"""Memory Router — reference implementation.

Access control for AI persona memory: filter *before* anything is
handed to the model.

Every record has an owner and a class (private or shared). Every
persona's access is decided by an explicit matrix plus per-record
grants from the owner. The default is deny: a persona sees its own
private records, all shared (operational) records, and nothing else
unless a grant says otherwise.

The router is a filter, not an authentication system. The caller is
responsible for passing an already-authenticated persona ID.

Python 3.9+, standard library only.
"""

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Memory:
    key: str
    owner: str
    text: str
    shared: bool = False  # shared = operational record, visible to all personas


class MemoryRouter:
    def __init__(self, personas):
        personas = tuple(personas)
        if not personas:
            raise ValueError("At least one persona is required")
        if len(set(personas)) != len(personas):
            raise ValueError("Duplicate persona ID")
        self._personas = frozenset(personas)
        self._records = {}
        self._record_grants = set()  # (key, reader) — granted by the record's owner
        self._class_grants = set()   # (owner, reader) — granted by the access matrix

    # -- construction -----------------------------------------------------

    @classmethod
    def from_example(cls, path):
        """Build a router from a matrix file like
        ``examples/access_matrix.example.json``.

        Matrix entries set to ``true`` (other than self-access, which is
        always allowed) become class grants: the reader may see all of
        the owner's private records. Everything else stays denied.
        """
        with open(path, encoding="utf-8") as f:
            spec = json.load(f)
        router = cls(spec["personas"])
        for owner, row in spec.get("matrix", {}).items():
            router._validate(owner)
            for reader, allowed in row.items():
                router._validate(reader)
                if allowed and reader != owner:
                    router._class_grants.add((owner, reader))
        return router

    # -- records ----------------------------------------------------------

    def _validate(self, persona):
        if persona not in self._personas:
            raise ValueError("Unknown persona: %r" % (persona,))

    def put(self, owner, key, text, *, shared=False):
        """Store a record. ``shared=True`` marks an operational record
        that every persona may read. Anything else is private."""
        self._validate(owner)
        if key in self._records:
            raise ValueError("Duplicate key: %r" % (key,))
        self._records[key] = Memory(key, owner, text, shared)

    # -- grants (owner only) ----------------------------------------------

    def grant(self, owner, key, reader):
        """Let ``reader`` see one private record. Only the record's
        owner may grant access to it."""
        self._validate(owner)
        self._validate(reader)
        record = self._records.get(key)
        if record is None or record.owner != owner:
            raise PermissionError("Only the owner may grant access")
        self._record_grants.add((key, reader))

    def revoke(self, owner, key, reader):
        self._validate(owner)
        self._validate(reader)
        record = self._records.get(key)
        if record is None or record.owner != owner:
            raise PermissionError("Only the owner may revoke access")
        self._record_grants.discard((key, reader))

    # -- reads --------------------------------------------------------------

    def _can_read(self, record, reader):
        return (
            record.shared
            or record.owner == reader
            or (record.key, reader) in self._record_grants
            or (record.owner, reader) in self._class_grants
        )

    def visible(self, persona):
        """All records ``persona`` is allowed to see, in insert order."""
        self._validate(persona)
        return tuple(r for r in self._records.values() if self._can_read(r, persona))

    def search(self, persona, query):
        """Case-insensitive substring search. Authorization is applied
        *before* content matching, so a matching-but-forbidden record
        is indistinguishable from a nonexistent one."""
        return tuple(
            r for r in self.visible(persona) if query.casefold() in r.text.casefold()
        )

    def visible_records(self, persona_id, query=None):
        """Convenience wrapper: the records to hand to the model.
        Pass ``query`` to narrow by content after filtering."""
        if query is None:
            return self.visible(persona_id)
        return self.search(persona_id, query)
