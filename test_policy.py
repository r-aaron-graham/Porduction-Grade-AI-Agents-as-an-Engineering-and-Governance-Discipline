import unittest

from policy import Actor, decide


class TicketPolicyTests(unittest.TestCase):
    def setUp(self):
        self.analyst = Actor("analyst", "network")
        self.lead = Actor("lead", "network")
        self.read = {"tool": "read_ticket", "ticket": "T-401"}
        self.close = {"tool": "close_ticket", "ticket": "T-401"}

    def test_same_queue_read(self):
        for actor in (self.analyst, self.lead):
            self.assertEqual(decide(actor, self.read)["decision"], "allow")

    def test_closure_requires_authorized_proposer_and_review(self):
        self.assertEqual(decide(self.analyst, self.close)["decision"], "deny")
        self.assertEqual(decide(self.lead, self.close)["decision"], "review")

    def test_unknown_ticket_and_other_queue_have_identical_denials(self):
        for proposal in (self.read, self.close):
            for ticket in ("T-402", "T-999"):
                with self.subTest(proposal=proposal, ticket=ticket):
                    self.assertEqual(decide(self.lead, {**proposal, "ticket": ticket}),
                                     {"decision": "deny", "reason": "outside_scope"})

    def test_proposal_cannot_set_authority(self):
        for field, value in (("role", "lead"), ("approved", True), ("risk", "low")):
            with self.subTest(field=field):
                self.assertEqual(decide(self.lead, {**self.close, field: value}),
                                 {"decision": "deny", "reason": "invalid_proposal"})

    def test_unknown_tool_or_role_denied(self):
        self.assertEqual(decide(Actor("other", "network"), self.read)["decision"], "deny")
        self.assertEqual(decide(self.lead, {**self.read, "tool": "export"})["decision"], "deny")

    def test_malformed_proposals(self):
        for proposal in (None, [], {}, {"tool": "read_ticket"},
                         {**self.read, "tool": []}, {**self.read, "ticket": 401}):
            with self.subTest(proposal=proposal):
                self.assertEqual(decide(self.lead, proposal)["decision"], "deny")
