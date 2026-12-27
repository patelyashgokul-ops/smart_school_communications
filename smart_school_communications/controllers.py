from weasyprint import HTML
from weasyprint.urls import URLFetcher

from odoo import http
from odoo.http import request
from odoo.http.stream import content_disposition
from odoo.addons.smart_school_portal.controllers import ParentPortal, private, unavailable
from odoo.addons.smart_school_portal.family import Family

from .publications import management


def board(page):
    """Build only the selected enrollment's view. Never send the class roll to a guardian."""
    if not page or not page.link.academic_access:
        return None
    audience = [("company_id", "=", page.company.id), ("year_id", "=", page.record.year_id.id),
                ("recipient_ids", "in", page.record.ids), ("state", "=", "published"),
                ("day", "<=", page.today)]
    work = page.env["school.homework"].sudo().search(audience, order="due_date desc, id desc")
    items = page.env["school.notice"].sudo().search(audience + [
        "|", ("expires_on", "=", False), ("expires_on", ">=", page.today)], order="day desc, id desc")
    docs = page._find("school.certificate", [("state", "in", ["issued", "revoked"])], order="issued_on desc, id desc")
    ordered = sorted(work, key=lambda h: (h.due_date < page.today,
                                           h.due_date.toordinal() * (-1 if h.due_date < page.today else 1)))
    return {
        "url": page.path + "/updates",
        "work": [dict(name=h.name, body=h.body, day=page._date(h.day), due=page._date(h.due_date),
                      subject=h.subject_id.name, past=h.due_date < page.today, audience=h.audience_label)
                 for h in ordered],
        "notices": [dict(name=n.name, body=n.body, day=page._date(n.day), scope=n.scope,
                         label=n.audience_label, expires=page._date(n.expires_on)) for n in items],
        "docs": [dict(number=d.number, name=d.snapshot["title"], day=page._date(d.issued_on),
                      href=f"{page.path}/certificate/{d.id}.pdf" if d.state == "issued" else False)
                 for d in docs],
    }


def certificate_pdf(doc):
    if not doc or doc.state != "issued" or not doc.snapshot:
        return unavailable()
    markup = request.env["ir.qweb"]._render("smart_school_communications.certificate_pdf", {"d": doc.snapshot})
    payload = HTML(string=str(markup), url_fetcher=URLFetcher(
        allowed_protocols=set(), allow_redirects=False, fail_on_errors=True)).write_pdf()
    return private(request.make_response(payload, headers=[
        ("Content-Type", "application/pdf"),
        ("Content-Disposition", content_disposition(f"School-{doc.number}.pdf")),
    ]))


class SchoolCommunications(ParentPortal):
    @http.route()
    def my_school(self, child=None, year=None, **kw):
        response = super().my_school(child=child, year=year, **kw)
        context = getattr(response, "qcontext", None)
        if context and context.get("profile") and context["profile"].get("academic"):
            context["profile"]["board"] = board(Family(request.env).select(child, year))
        return response

    @http.route("/my/school/<int:child>/<int:year>/updates", type="http", website=True,
                auth="user", methods=["GET"])
    def school_updates(self, child, year, **kw):
        page = Family(request.env).select(child, year)
        data = board(page)
        if not data:
            return unavailable()
        values = self._prepare_portal_layout_values()
        values.update({"page_name": "my_school", "identity": page.identity(), "board": data})
        return private(request.render("smart_school_communications.board", values))

    @http.route("/my/school/<int:child>/<int:year>/certificate/<int:doc>.pdf",
                type="http", auth="user", methods=["GET"])
    def guardian_certificate(self, child, year, doc, **kw):
        page = Family(request.env).select(child, year)
        if not page or not page.link.academic_access:
            return unavailable()
        return certificate_pdf(page._find("school.certificate", [("id", "=", doc), ("state", "=", "issued")]))

    @http.route("/school/certificates/<int:company>/<int:doc>.pdf", type="http", auth="user", methods=["GET"])
    def staff_certificate(self, company, doc, **kw):
        env = request.env
        if not env.user._is_internal() or not management(env) or company not in env.user.company_ids.ids:
            return unavailable()
        docs = env["school.certificate"].with_context(allowed_company_ids=[company])
        return certificate_pdf(docs.search([("id", "=", doc), ("company_id", "=", company),
                                           ("state", "=", "issued")], limit=1))
