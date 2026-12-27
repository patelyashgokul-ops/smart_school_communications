from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

from .publications import HEADS, clean_defaults, management, school_day

KINDS = [("enrollment", "Enrollment certificate"), ("achievement", "Certificate of achievement"),
         ("participation", "Certificate of participation"), ("conduct", "Conduct certificate")]


class Certificate(models.Model):
    _name = "school.certificate"
    _description = "Student certificate"
    _inherit = "school.owned"
    _order = "id desc"
    _rec_names_search = ["number", "student_id.name", "student_id.admission_no"]

    enrollment_id = fields.Many2one("school.enrollment", required=True, check_company=True,
                                    ondelete="restrict", index=True)
    student_id = fields.Many2one(related="enrollment_id.student_id", store=True, index=True)
    year_id = fields.Many2one(related="enrollment_id.year_id", store=True)
    kind = fields.Selection(KINDS, default="enrollment", required=True)
    details = fields.Text(string="Certificate statement",
                          help="Printed exactly as entered. Include the award, activity or purpose, up to 450 characters.")
    state = fields.Selection([("draft", "Draft"), ("issued", "Issued"), ("revoked", "Revoked")],
                             index=True, readonly=True, default="draft", required=True, copy=False)
    number = fields.Char(string="Certificate number", readonly=True, copy=False, index=True)
    issued_on = fields.Date(readonly=True, copy=False)
    issued_by = fields.Many2one("res.users", readonly=True, copy=False)
    revoked_at = fields.Datetime(readonly=True, copy=False)
    revoked_by = fields.Many2one("res.users", readonly=True, copy=False)
    reason = fields.Text(string="Revocation reason", readonly=True, copy=False)
    snapshot = fields.Json(readonly=True, copy=False)
    _number_unique = models.Constraint("UNIQUE(company_id, number)", "Certificate number already issued.")
    _editable = frozenset({"enrollment_id", "kind", "details", "company_id"})
    _locked = frozenset({"state", "student_id", "year_id", "number", "issued_on", "issued_by", "revoked_at",
                         "revoked_by", "reason", "snapshot"})

    @api.depends("number", "kind", "student_id.name")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = "%s · %s" % (rec.number or rec.env._("Draft"), rec.student_id.name or "")

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access("create")
        if any(set(vals) - self._editable for vals in vals_list):
            raise AccessError(self.env._("Use Issue certificate to assign an official number."))
        docs = super(Certificate, clean_defaults(self, self._locked)).create(vals_list)
        docs._validate_document()
        return docs

    def _validate_document(self):
        for rec in self:
            if not management(self.env) or rec.company_id != self.env.company:
                raise AccessError(self.env._("School management access for the selected school is required."))
            rec.enrollment_id.check_access("read")
            if rec.enrollment_id.company_id != rec.company_id:
                raise ValidationError(self.env._("Choose an enrollment from this school."))
            note = rec.details or ""
            if len(note) > 450 or len(note.splitlines()) > 6:
                raise ValidationError(self.env._("Limit the printed statement to 450 characters and six lines."))

    def write(self, vals):
        self.check_access("write")
        self._serialize()
        if set(vals) - self._editable or any(rec.state != "draft" for rec in self):
            raise AccessError(self.env._("Only the contents of a draft certificate can be changed."))
        result = super().write(vals)
        self._validate_document()
        return result

    def _principal(self):
        self.ensure_one()
        self._role("principal")
        self.check_access("write")
        self._serialize()
        self._validate_document()

    def action_issue(self):
        self._principal()
        if self.state == "issued":
            return True
        if self.state != "draft":
            raise UserError(self.env._("A revoked certificate keeps its number. Issue a new document instead."))
        details = (self.details or "").strip()
        if not details and self.kind != "enrollment":
            raise ValidationError(self.env._("Enter the achievement, participation or conduct statement."))
        enrollment = self.enrollment_id
        enrollment.year_id.sudo()._serialize()
        issued = school_day(self.company_id)
        placement = enrollment.placement_ids.filtered(lambda p: p.date_from <= issued).sorted(
            lambda p: (p.date_from, p.id), reverse=True)[:1]
        if not placement:
            raise UserError(self.env._("The student has not yet started this school year."))
        student = enrollment.student_id
        number = self.env["ir.sequence"].next_by_code("school.certificate")
        if not number:
            raise UserError(self.env._("Configure the school certificate sequence first."))
        snapshot = dict(number=number, title=dict(KINDS)[self.kind], school=self.company_id.name,
                        pupil=student.name, admission=student.admission_no, year=enrollment.year_id.name,
                        grade=enrollment.grade_id.name, section=placement.section_id.name,
                        roll=placement.roll_no, details=details, date=issued.strftime("%d %B %Y"),
                        issuer=self.env.user.name)
        return super().write({"number": number, "issued_on": issued, "issued_by": self.env.uid,
                              "state": "issued", "snapshot": snapshot})

    def _revoke(self, reason):
        self._principal()
        if self.state != "issued" or not (reason or "").strip():
            raise UserError(self.env._("Choose an issued document and provide the reason for revocation."))
        return super().write({"state": "revoked", "revoked_by": self.env.uid,
                              "revoked_at": fields.Datetime.now(), "reason": reason.strip()})

    def action_download(self):
        self.ensure_one()
        self.check_access("read")
        if not management(self.env) or self.company_id != self.env.company or self.state != "issued":
            raise AccessError(self.env._("Select an issued certificate in this school."))
        return {"type": "ir.actions.act_url", "target": "download",
                "url": f"/school/certificates/{self.company_id.id}/{self.id}.pdf"}


class Revoke(models.TransientModel):
    _name = "school.certificate.revoke"
    _description = "Revoke an issued school certificate"

    certificate_id = fields.Many2one("school.certificate", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.check_access("read")
        self.certificate_id._revoke(self.reason)
        return {"type": "ir.actions.act_window_close"}


class Student(models.Model):
    _inherit = "school.student"

    certificate_ids = fields.One2many("school.certificate", "student_id", string="Certificates",
                                      groups=HEADS, readonly=True)
