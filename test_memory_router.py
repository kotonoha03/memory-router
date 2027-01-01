import os
import unittest

from memory_router import MemoryRouter

EXAMPLE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "examples",
    "access_matrix.example.json",
)


class DefaultDenyTests(unittest.TestCase):
    def setUp(self):
        self.router = MemoryRouter(["archivist", "scout", "mediator"])
        for persona in ("archivist", "scout", "mediator"):
            self.router.put(persona, persona + "-note", "private note")

    def test_each_persona_sees_only_its_own_private_records(self):
        for persona in ("archivist", "scout", "mediator"):
            owners = [r.owner for r in self.router.search(persona, "private")]
            self.assertEqual(owners, [persona])

    def test_shared_records_are_visible_to_everyone(self):
        self.router.put("scout", "runbook", "release checklist", shared=True)
        for persona in ("archivist", "scout", "mediator"):
            keys = [r.key for r in self.router.visible(persona)]
            self.assertIn("runbook", keys)

    def test_unknown_persona_is_rejected(self):
        with self.assertRaises(ValueError):
            self.router.visible("nobody")


class MatrixGrantTests(unittest.TestCase):
    def setUp(self):
        self.router = MemoryRouter.from_example(EXAMPLE)
        self.router.put("archivist", "a1", "archived decision")
        self.router.put("mediator", "m1", "mediation memo")

    def test_matrix_grant_opens_a_whole_owner(self):
        # The example matrix grants the mediator read access to the archive.
        keys = [r.key for r in self.router.visible("mediator")]
        self.assertIn("a1", keys)

    def test_matrix_grant_is_one_way(self):
        keys = [r.key for r in self.router.visible("archivist")]
        self.assertNotIn("m1", keys)

    def test_unlisted_pairs_stay_denied(self):
        keys = [r.key for r in self.router.visible("scout")]
        self.assertNotIn("a1", keys)
        self.assertNotIn("m1", keys)


class RecordGrantTests(unittest.TestCase):
    def setUp(self):
        self.router = MemoryRouter(["archivist", "scout", "mediator"])
        self.router.put("archivist", "draft", "unreleased draft")

    def test_grant_and_revoke(self):
        self.assertEqual(self.router.search("scout", "draft"), ())
        self.router.grant("archivist", "draft", "scout")
        self.assertEqual(len(self.router.search("scout", "draft")), 1)
        self.router.revoke("archivist", "draft", "scout")
        self.assertEqual(self.router.search("scout", "draft"), ())

    def test_only_the_owner_may_grant(self):
        with self.assertRaises(PermissionError):
            self.router.grant("scout", "draft", "mediator")


class FilterBeforeMatchTests(unittest.TestCase):
    def test_a_matching_but_forbidden_record_is_invisible(self):
        router = MemoryRouter(["archivist", "scout"])
        router.put("archivist", "k", "the launch code is in this note")
        # The text matches the query, but the scout has no grant:
        # the result must be empty, not redacted.
        self.assertEqual(router.search("scout", "launch code"), ())


if __name__ == "__main__":
    unittest.main()
