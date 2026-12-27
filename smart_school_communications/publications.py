"""Staff publications. Freeze the class roll once and check guardian grants on each visit."""
from odoo import api, Command, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

HEADS = "smart_school_core.group_manager,smart_school_core.group_principal"


def management(env):
    return env.su or any(env.user.has_group(role) for role in HEADS.split(","))


def school_day(company):
    tz = company.sudo().partner_id.tz or "UTC"
    return fields.Date.context_today(company.with_context(tz=tz))


def clean_defaults(records, protected):
    context = {key: value for key, value in records.env.context.items()
               if not (key.startswith("default_") and key[8:] in protected)}
    return records.with_context(context)


class Publication(models.AbstractModel):
    _name = "school.publication"
    _inherit = "school.owned"
    _description = "School publication workflow"
    _order = "day desc, id desc"

    name = fields.Char(string="Title", required=True, size=140)
    body = fields.Text(string="Message", required=True)
    day = fields.Date(string="Class date", required=True,
                      default=lambda self: school_day(self.env.company),
                      help="Use the class roll on this date. Publishing shares the item immediately.")
    state = fields.Selection([("draft", "Draft"), ("published", "Published"), ("withdrawn", "Withdrawn")],
                             readonly=True, required=True, default="draft", index=True, copy=False)
    published_by = fields.Many2one("res.users", readonly=True, copy=False)
    published_at = fields.Datetime(readonly=True, copy=False)
    withdrawn_by = fields.Many2one("res.users", readonly=True, copy=False)
    withdrawn_at = fields.Datetime(readonly=True, copy=False)
    recipient_count = fields.Integer(readonly=True, copy=False)
    recipient_ids = fields.Many2many("school.enrollment", readonly=True, copy=False, groups=HEADS,
                                     string="Recipient enrollments", check_company=True)
    audience_label = fields.Char(readonly=True, copy=False)
    _protected = frozenset({"state", "recipient_count", "recipient_ids", "published_by",
                            "published_at", "withdrawn_at", "withdrawn_by", "audience_label"})

    @api.model_create_multi
    def create(self, vals_list):
        self.check_access("create")
        if any(self._protected.intersection(vals) for vals in vals_list):
            raise AccessError(self.env._("Use the publication workflow to set recipients and status."))
        records = super(Publication, clean_defaults(self, self._protected)).create(vals_list)
        records._validate_draft()
        return records

    def _check_staff(self):
        self.ensure_one()
        if self.company_id != self.env.company:
            raise AccessError(self.env._("Select the relevant school first."))
        if not management(self.env):
            if (self._name != "school.homework"
                    or not self.env.user.has_group("smart_school_academics.group_teacher")
                    or self.assignment_id.teacher_id.user_id != self.env.user):
                raise AccessError(self.env._("Use one of your own teaching assignments."))

    def _validate_draft(self):
        for rec in self:
            rec._check_staff()
            if not rec.name.strip() or not rec.body.strip():
                raise ValidationError(self.env._("Enter both a title and a message."))
            year = rec.year_id
            year.check_access("read")
            if year.company_id != rec.company_id or not year.date_start <= rec.day <= year.date_end:
                raise ValidationError(self.env._("Choose a class date in the selected school year."))
            if year.state != "open":
                raise UserError(self.env._("Use an open year for new publications."))
            rec._check_audience()

    def write(self, vals):
        self.check_access("write")
        if self._protected.intersection(vals):
            raise AccessError(self.env._("Use Publish or Withdraw."))
        self._serialize()
        for rec in self:
            rec._check_staff()
            if rec.state != "draft":
                raise UserError(self.env._("Published and withdrawn items are preserved. Create a new draft."))
        result = super().write(vals)
        self._validate_draft()
        return result

    def action_publish(self):
        self.ensure_one()
        self.check_access("write")
        self._check_staff()
        self._serialize()
        if self.state == "published":
            return True
        if self.state != "draft":
            raise UserError(self.env._("A withdrawn publication cannot be reused."))
        self.year_id.sudo()._serialize()
        self._validate_draft()
        if self.day > school_day(self.company_id):
            raise UserError(self.env._("A future class roll cannot be published yet."))
        extra, label = self._audience()
        placements = self.env["school.placement"].sudo().search([
            ("company_id", "=", self.company_id.id), ("year_id", "=", self.year_id.id),
            ("date_from", "<=", self.day), ("date_to", ">=", self.day),
            ("student_id.active", "=", True),
        ] + extra)
        enrollments = placements.enrollment_id
        if not enrollments:
            raise UserError(self.env._("No enrolled students match this audience and class date."))
        # Teachers only receive the count. The server builds every recipient from the scoped roll.
        return super(Publication, self.sudo()).write({
            "state": "published", "published_by": self.env.uid, "published_at": fields.Datetime.now(),
            "recipient_ids": [Command.set(enrollments.ids)], "recipient_count": len(enrollments),
            "audience_label": label,
        })

    def action_withdraw(self):
        self.ensure_one()
        self.check_access("write")
        self._check_staff()
        self._serialize()
        if self.state != "published":
            raise UserError(self.env._("Only published items can be withdrawn."))
        return super().write({"state": "withdrawn", "withdrawn_by": self.env.uid,
                              "withdrawn_at": fields.Datetime.now()})


class Homework(models.Model):
    _name = "school.homework"
    _inherit = "school.publication"
    _description = "Class homework"
    _protected = Publication._protected | {"year_id", "section_id", "subject_id"}

    assignment_id = fields.Many2one("school.teaching.assignment", required=True, check_company=True,
                                    ondelete="restrict", index=True)
    section_id = fields.Many2one(related="assignment_id.section_id", store=True)
    year_id = fields.Many2one(related="section_id.year_id", store=True)
    subject_id = fields.Many2one(related="assignment_id.subject_id", store=True)
    due_date = fields.Date(required=True)

    def _check_audience(self):
        self.assignment_id.check_access("read")
        if not self.assignment_id.date_from <= self.day <= self.assignment_id.date_to:
            raise ValidationError(self.env._("The class date must be within this teaching assignment."))
        if not self.day <= self.due_date <= self.year_id.date_end:
            raise ValidationError(self.env._("Choose a due date from the class date through the end of the year."))

    def _audience(self):
        return [("section_id", "=", self.section_id.id)], self.section_id.display_name


class Notice(models.Model):
    _name = "school.notice"
    _inherit = "school.publication"
    _description = "School notice or announcement"

    scope = fields.Selection([("section", "Class notice"), ("student", "Individual notice"),
                              ("school", "School announcement")], required=True, default="section", index=True)
    year_id = fields.Many2one("school.year", required=True, ondelete="restrict", check_company=True)
    section_id = fields.Many2one("school.section", ondelete="restrict", check_company=True)
    enrollment_id = fields.Many2one("school.enrollment", ondelete="restrict", check_company=True)
    expires_on = fields.Date(string="Show through", help="Leave empty to keep this notice in the year history.")

    @api.onchange("scope", "year_id")
    def _clear_target(self):
        self.enrollment_id = False
        self.section_id = False

    def _check_audience(self):
        if self.expires_on and self.expires_on < self.day:
            raise ValidationError(self.env._("The display end cannot precede the class date."))
        if self.scope == "section":
            self.section_id.check_access("read")
            if self.section_id.year_id != self.year_id or self.enrollment_id:
                raise ValidationError(self.env._("Choose one section in this academic year."))
        elif self.scope == "student":
            self.enrollment_id.check_access("read")
            if self.enrollment_id.year_id != self.year_id or self.section_id:
                raise ValidationError(self.env._("Choose one enrollment in this academic year."))
        elif self.scope != "school" or self.section_id or self.enrollment_id:
            raise ValidationError(self.env._("A school announcement covers all classes in this year."))

    def _audience(self):
        if self.scope == "student":
            return [("enrollment_id", "=", self.enrollment_id.id)], self.env._("Individual notice")
        if self.scope == "section":
            return [("section_id", "=", self.section_id.id)], self.section_id.display_name
        return [], self.env._("All classes")


class TeachingAssignment(models.Model):
    _inherit = "school.teaching.assignment"

    def write(self, vals):
        if set(vals) & {"teacher_id", "subject_id", "section_id", "date_from", "date_to"}:
            self.check_access("write")
            if self.env["school.homework"].sudo().search_count([("assignment_id", "in", self.ids)]):
                raise UserError(self.env._("This assignment has homework. Create another assignment for a new period."))
        return super().write(vals)
