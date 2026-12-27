from datetime import timedelta
from io import BytesIO

from PyPDF2 import PdfReader
from odoo import Command, fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import HttpCase, tagged
from odoo.addons.smart_school_operations.qa.scenario import SchoolScenario
from odoo.addons.smart_school_portal.family import Family, url

from ..controllers import board


@tagged("post_install", "-at_install")
class TestCommunications(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        s = cls.s = SchoolScenario(cls.env)
        cls.sibling = s.admit("Sibling test", 18, s.b)
        cls.same = s.admit("Classmate test", 23, s.a)
        cls.grant = s.e.student_id.guardian_ids
        for e in (s.e, cls.sibling, cls.same):
            e.student_id.guardian_ids.write({"academic_access": True, "financial_access": True})
        cls.parent = cls.env["res.users"].with_context(no_reset_password=True).create({
            "partner_id": s.parent.id, "name": s.parent.name, "login": "qa.family.08@example.invalid",
            "group_ids": [Command.set([cls.env.ref("base.group_portal").id])]})
        cls.env.flush_all()

    def work(self, **values):
        s = self.s
        defaults = dict(name="Test fractions", body="Chapter three", assignment_id=s.assignments[0].id,
                        day="2025-06-02", due_date="2025-06-10")
        return s.as_user("homework", s.teacher).create(defaults | values)

    def note(self, scope="section", **values):
        s = self.s
        defaults = dict(name="Notice for " + scope, day="2025-06-02", year_id=s.year.id,
                        scope=scope, body="Office hours")
        if scope == "section":
            defaults["section_id"] = s.a.id
        elif scope == "student":
            defaults["enrollment_id"] = s.e.id
        return s.as_user("notice", s.manager).create(defaults | values)

    def document(self, issue=True, **values):
        s = self.s
        draft = s.as_user("certificate", s.manager).create(dict(enrollment_id=s.e.id) | values)
        if issue:
            draft.with_user(s.principal).action_issue()
        return draft

    def view(self, e):
        env = self.env["res.users"].with_user(self.parent).env
        return board(Family(env).select(e.student_id.id, e.year_id.id))

    def login(self, who=None):
        self.env.flush_all()
        who = who or self.parent
        self.authenticate(who.login, who.login)

    def download(self, e, doc):
        return self.url_open(f"{url(e)}/certificate/{doc.id}.pdf", timeout=35)

    def test_d02_distinct_audiences(self):
        s = self.s
        work = self.work()
        note = self.note()
        self.assertFalse(self.view(s.e)["work"])
        self.assertFalse(self.view(s.e)["notices"])
        work.action_publish()
        note.action_publish()
        self.note("student").action_publish()
        self.note("school").action_publish()
        self.document()
        first, sibling, same = [self.view(e) for e in (s.e, self.sibling, self.same)]
        self.assertEqual((work.recipient_count, note.recipient_count), (2, 2))
        self.assertEqual([len(first[k]) for k in ("work", "notices", "docs")], [1, 3, 1])
        self.assertEqual([len(sibling[k]) for k in ("work", "notices", "docs")], [0, 1, 0])
        self.assertEqual([len(same[k]) for k in ("work", "notices", "docs")], [1, 2, 0])
        self.assertEqual(sibling["notices"][0]["scope"], "school")

    def test_homework_role_and_content(self):
        s = self.s
        h = self.work()
        h.body = "Bring your notebook"
        with self.assertRaises(AccessError):
            h.with_user(s.other).action_publish()
        with self.assertRaises(AccessError):
            h.with_user(s.transport).check_access("read")
        h.action_publish()
        h.action_publish()
        self.assertEqual(h.recipient_count, 2)
        self.assertEqual(self.view(s.e)["work"][0]["body"], "Bring your notebook")
        with self.assertRaises(UserError):
            h.write({"name": "Change"})
        with self.assertRaises(AccessError):
            h.write({"recipient_count": 0})
        h.action_withdraw()
        self.assertFalse(self.view(s.e)["work"])
        with self.assertRaises(UserError):
            h.action_publish()

    def test_publication_validation(self):
        with self.assertRaises(ValidationError):
            self.work(due_date="2025-06-01")
        with self.assertRaises(ValidationError):
            self.work(due_date="2026-07-01")
        with self.assertRaises(ValidationError):
            self.note(section_id=self.s.c.id)
        with self.assertRaises(ValidationError):
            self.note("school", enrollment_id=self.s.e.id)
        with self.assertRaises(ValidationError):
            self.note("student", expires_on="2025-05-30")
        with self.assertRaises(UserError):
            self.note(day="2025-06-01").action_publish()
        with self.assertRaises(AccessError):
            self.work(state="published")
        with self.assertRaises(AccessError):
            self.note(recipient_ids=[Command.set([self.s.e.id])])

    def test_pinned_roll_after_transfer(self):
        s = self.s
        work = self.work()
        work.action_publish()
        s.as_user("transfer", s.manager).create({
            "enrollment_id": s.e.id, "section_id": s.b.id, "date_from": "2025-06-12",
            "reason": "Move to B"}).action_apply()
        self.work(day="2025-06-13", due_date="2025-06-18", name="Later A").action_publish()
        self.note(section_id=s.b.id, day="2025-06-13").action_publish()
        self.assertEqual([r["name"] for r in self.view(s.e)["work"]], ["Test fractions"])
        self.assertEqual(len(self.view(s.e)["notices"]), 1)
        self.assertEqual(len(self.view(self.same)["work"]), 2)

    def test_expiry_and_removal(self):
        n = self.note(expires_on="2025-06-12")
        n.action_publish()
        self.assertEqual(n.state, "published")
        self.assertFalse(self.view(self.s.e)["notices"])
        active = self.note()
        active.action_publish()
        self.assertTrue(self.view(self.s.e)["notices"])
        active.action_withdraw()
        self.assertFalse(self.view(self.s.e)["notices"])

    def test_closed_year(self):
        s = self.s
        h = self.work()
        s.year.write({"state": "closed"})
        with self.assertRaises(UserError):
            h.action_publish()
        with self.assertRaises(UserError):
            self.note()
        self.assertEqual(self.document().state, "issued")

    def test_principal_issues_once(self):
        doc = self.document(issue=False)
        with self.assertRaises(AccessError):
            doc.action_issue()
        head = doc.with_user(self.s.principal)
        head.action_issue()
        first = doc.number
        head.action_issue()
        self.assertTrue(first)
        self.assertEqual(doc.number, first)
        self.assertEqual(doc.snapshot["pupil"], "Sample Pupil")
        self.assertEqual(doc.issued_by, self.s.principal)
        self.assertIn(doc, self.s.e.student_id.certificate_ids)
        second = self.document()
        self.assertNotEqual(second.number, first)
        with self.assertRaises(AccessError):
            head.write({"details": "Amended"})
        with self.assertRaises(AccessError):
            self.document(number="Reserved")

    def test_certificate_statement_and_roles(self):
        doc = self.document(False, kind="achievement")
        with self.assertRaises(ValidationError):
            doc.with_user(self.s.principal).action_issue()
        with self.assertRaises(ValidationError):
            doc.write({"details": "x" * 451})
        with self.assertRaises(AccessError):
            doc.with_user(self.s.teacher).check_access("read")
        with self.assertRaises(AccessError):
            self.note().with_user(self.s.teacher).action_publish()
        for model in ("school.homework", "school.notice", "school.certificate"):
            with self.assertRaises(AccessError):
                self.env[model].with_user(self.parent).check_access("read")

    def test_revocation_and_replacement(self):
        s = self.s
        doc = self.document()
        with self.assertRaises(AccessError):
            doc._revoke("No delegation")
        wizard = s.as_user("certificate.revoke", s.principal).create({
            "certificate_id": doc.id, "reason": "School office correction"})
        wizard.action_confirm()
        self.assertEqual((doc.state, doc.revoked_by), ("revoked", s.principal))
        self.assertEqual(doc.reason, "School office correction")
        self.assertFalse(self.view(s.e)["docs"][0]["href"])
        with self.assertRaises(UserError):
            doc.with_user(s.principal).action_issue()
        self.login()
        self.assertEqual(self.download(s.e, doc).status_code, 404)
        content = self.url_open(url(s.e) + "/updates").text
        self.assertIn("Revoked", content)
        self.assertNotIn("School office correction", content)
        self.assertNotEqual(self.document().number, doc.number)

    def test_promotion_history(self):
        s = self.s
        h = self.work()
        h.action_publish()
        doc = self.document()
        snapshot = dict(doc.snapshot)
        batch = s.batch(s.publish())
        for roll, line in enumerate(batch.line_ids, start=12):
            line.write({"roll_no": roll})
        batch.action_confirm()
        later = batch.line_ids.filtered(lambda r: r.source_id.id == s.e.id).next_id.sudo()
        self.assertEqual(s.e.state, "completed")
        self.assertEqual(later.previous_id, s.e)
        self.assertTrue(self.view(s.e)["docs"])
        self.assertFalse(self.view(later)["docs"])
        self.assertFalse(self.view(later)["work"])
        self.assertEqual(snapshot, doc.snapshot)
        self.login()
        self.assertEqual(self.download(later, doc).status_code, 404)
        self.assertEqual(self.download(s.e, doc).status_code, 200)

    def test_portal_pdf(self):
        s = self.s
        draft = self.document(False)
        issued = self.document(kind="achievement", details="Science exhibition")
        self.work().action_publish()
        self.note("student").action_publish()
        self.login()
        home = self.url_open(url(s.e))
        self.assertIn(url(s.e) + "/updates", home.text)
        page = self.url_open(url(s.e) + "/updates")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Test fractions", page.text)
        self.assertIn("Notice for student", page.text)
        self.assertIn("no-store", page.headers["Cache-Control"])
        self.assertNotIn("Notice for student", self.url_open(url(self.sibling) + "/updates").text)
        pdf = self.download(s.e, issued)
        self.assertEqual(pdf.status_code, 200)
        self.assertIn("no-store", pdf.headers["Cache-Control"])
        result = PdfReader(BytesIO(pdf.content))
        self.assertEqual(len(result.pages), 1)
        body = result.pages[0].extract_text()
        for key in ("Sample Pupil", issued.number, "Science exhibition", "School QA 25"):
            self.assertIn(key, body)
        self.assertEqual(self.download(s.e, draft).status_code, 404)
        self.assertEqual(self.download(self.sibling, issued).status_code, 404)
        self.assertEqual(self.download(self.same, issued).status_code, 404)

    def test_staff_download(self):
        doc = self.document()
        path = doc.action_download()["url"]
        self.login(self.s.principal)
        self.assertEqual(self.url_open(path).status_code, 200)
        self.login(self.s.teacher)
        self.assertEqual(self.url_open(path).status_code, 404)
        self.login(self.parent)
        self.assertEqual(self.url_open(path).status_code, 404)

    def test_finance_only_and_expired(self):
        s = self.s
        doc = self.document()
        self.login()
        self.assertEqual(self.download(s.e, doc).status_code, 200)
        self.grant.write({"academic_access": False})
        self.env.flush_all()
        self.assertNotIn('id="school-updates"', self.url_open(url(s.e)).text)
        self.assertEqual(self.url_open(url(s.e) + "/updates").status_code, 404)
        self.assertEqual(self.download(s.e, doc).status_code, 404)
        self.grant.write({"academic_access": True, "valid_from": fields.Date.today() - timedelta(days=30),
                          "valid_to": fields.Date.today() - timedelta(days=5)})
        self.env.flush_all()
        self.assertEqual(self.download(s.e, doc).status_code, 404)

    def test_school_scope(self):
        school = self.env["res.company"].create({"name": "Other School 08"})
        with self.assertRaises((AccessError, ValidationError, UserError)):
            self.note(company_id=school.id)
        with self.assertRaises((AccessError, ValidationError, UserError)):
            self.document(company_id=school.id)
        doc = self.document()
        self.login(self.s.principal)
        self.assertEqual(self.url_open(f"/school/certificates/{school.id}/{doc.id}.pdf").status_code, 404)


    def test_draft_defaults_and_staff_roll(self):
        s = self.s
        n = s.as_user("notice", s.manager).with_context(
            default_state="published", default_recipient_count=10, default_recipient_ids=[self.sibling.id]).create({
                "year_id": s.year.id, "day": "2025-06-02", "scope": "section", "section_id": s.a.id,
                "name": "Draft notice", "body": "Book collection"})
        self.assertEqual((n.state, n.recipient_count), ("draft", 0))
        self.assertFalse(n.recipient_ids)
        h = self.work()
        h.action_publish()
        roster = h.with_user(s.principal).recipient_ids
        self.assertEqual(set(roster.ids), {s.e.id, self.same.id})
        with self.assertRaises(AccessError):
            h.read(["recipient_ids"])
        draft = s.as_user("certificate", s.manager).with_context(
            default_number="Custom", default_state="issued").create({"enrollment_id": s.e.id})
        self.assertFalse(draft.number)
        self.assertEqual(draft.state, "draft")

    def test_assignment_and_visibility(self):
        s = self.s
        h = self.work()
        h.action_publish()
        with self.assertRaises(UserError):
            s.assignments[0].write({"date_to": "2025-12-31"})
        with self.assertRaises(AccessError):
            h.with_user(s.other).action_withdraw()
        with self.assertRaises(AccessError):
            self.note().with_user(s.billing).check_access("read")
        self.assertEqual(h.state, "published")
        self.grant.write({"academic_access": False, "financial_access": False})
        self.assertIsNone(self.view(s.e))
        self.assertTrue(self.view(self.same)["work"])

