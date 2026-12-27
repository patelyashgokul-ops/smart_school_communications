"""Optional, persistent 32-student fixture for a fresh disposable Odoo demo only.

Use Odoo shell as documented in docs/Green-Valley-GU.md. The ordinary View demo
action is read-only and never runs this file. No login passwords are supplied.
"""
from datetime import date, timedelta
from runpy import run_path

from odoo import Command, fields
from odoo.tools import file_path
from odoo.addons.smart_school.demo_dashboard import sample_roll, demo_days, demo_events


def build(root):
    if not root.cr.dbname.startswith("ss5_demo_gv"):
        raise RuntimeError("Use a separate new ss5_demo_gv... database with Odoo demo data.")
    app = root.ref("smart_school_core.aarav", raise_if_not_found=False)
    if not app or root.company != root.ref("base.main_company") or app.company_id != root.company:
        raise RuntimeError("Install the entire app with --with-demo on a fresh demo database.")
    done = "smart_school_communications.green_valley_ready"
    config = root["ir.config_parameter"].sudo()
    if config.get_bool(done):
        print("Green Valley was already loaded. No changes made.")
        return
    if (app.state != "draft" or root["school.student"].search_count([])
            or root["school.application"].search_count([]) != 1
            or root["school.year"].search_count([]) != 2
            or root["school.billing.run"].search_count([]) or root["school.event"].search_count([])):
        raise RuntimeError("This example needs a clean, disposable --with-demo installation.")
    if str(fields.Date.context_today(app)) < "2026-12-27":
        raise RuntimeError("Use the dashboard preview until the last fictional class date, 27 Dec 2026.")

    # These three existing school fixtures commit their stages. Run only in a
    # disposable database. In case of interruption, start with a new demo DB.
    for script in ("smart_school_operations/qa/grade_demo.py", "smart_school_portal/qa/enable_demo.py",
                   "smart_school_communications/qa/board_demo.py"):
        run_path(file_path(script), init_globals={"env": root})

    def staff(role):
        return root["res.users"].search([("login", "=", f"ss5.demo.{role}@example.invalid")]).ensure_one()

    manager, billing = staff("admin"), staff("billing")
    manager.write({"name": "Mira Shah", "group_ids": [Command.link(root.ref("smart_school_fees.group_billing").id)]})
    section = root.ref("smart_school_core.section_next")
    assignment = root["school.teaching.assignment"].search([("section_id", "=", section.id)]).ensure_one()
    year = section.year_id
    samples = list(sample_roll(2026))
    existing = root["school.enrollment"].search([("year_id", "=", year.id)])
    enrollments = {r.student_id.name: r for r in existing}
    for n, row in enumerate(samples):
        if row["name"] in enrollments:
            continue
        contact = root["res.partner"].create({"name": "Demo family " + row["name"]})
        application = root["school.application"].with_user(manager).create({
            "applicant_name": row["name"], "birth_date": "2013-07-18",
            "start_date": date(2026, 6, 2) + timedelta(days=n * 3),
            "guardian_partner_id": contact.id, "billing_partner_id": contact.id,
            "target_section_id": section.id, "requested_roll": row["roll"]})
        application.action_verify()
        application.with_user(staff("principal")).action_approve()
        application.action_confirm()
        enrollments[row["name"]] = application.sudo().enrollment_id
    if len(enrollments) != 32:
        raise RuntimeError("Unexpected Grade 8 roster.")
    for weekday in range(7):
        root["school.slot"].with_user(manager).create({
            "assignment_id": assignment.id, "weekday": str(weekday),
            "start_time": 11, "end_time": 12, "room": "North-108"})
    teacher = staff("teacher")
    for index, day in enumerate(demo_days(2026)):
        register = root["school.register"].with_user(teacher).create({"day": day, "assignment_id": assignment.id})
        absent = sum(row["attendance"][index] == "A" for row in samples)
        register.line_ids.write({"status": "present"})
        register.line_ids[:absent].write({"status": "absent"})
        register.action_confirm()

    runs = root["school.billing.run"].with_user(billing)
    aarav = runs.search([("enrollment_id", "=", enrollments["Aarav Patel"].id)]).ensure_one()
    bank = root["account.journal"].search([("company_id", "=", root.company.id), ("type", "=", "bank")], limit=1)
    method = bank.inbound_payment_method_line_ids.filtered(lambda line: line.code == "manual")[:1]
    for n, row in enumerate(sorted((p for p in samples if p["paid"]), key=lambda p: p["paid_on"])):
        run = aarav
        if row["name"] != "Aarav Patel":
            plan = root["school.fee.plan"].with_user(billing).create({
                "name": f"Demo tuition {n+1}", "year_id": year.id, "grade_id": section.grade_id.id,
                "currency_id": aarav.currency_id.id,
                "line_ids": [Command.create({"name": "Tuition", "amount": row["billed"],
                    "account_id": aarav.plan_id.line_ids[0].account_id.id, "installment": 1,
                    "due_date": date(2026, 11, 6) + timedelta(days=n*3)})]})
            run = runs.create({"plan_id": plan.id, "enrollment_id": enrollments[row["name"]].id,
                               "invoice_date": date(2026, 10, 2) + timedelta(days=n)})
            run.action_prepare()
            run.invoice_id.action_post()
        root["account.payment.register"].with_user(billing).with_context(
            active_model="account.move", active_ids=run.invoice_id.ids).create({
                "payment_date": row["paid_on"], "journal_id": bank.id, "payment_method_line_id": method.id,
                "amount": row["paid"], "currency_id": run.currency_id.id})._create_payments()
    for event in demo_events(2026):
        root["school.event"].with_user(manager).create({
            "year_id": year.id, "name": event["name"], "location": event["location"],
            "day": event["day"], "start_hour": float(event["time"].split(":")[0])})
    data = root["school.dashboard"].with_user(manager).get_dashboard(year.id, day="2026-12-27")
    if (data["students"] != 32 or data["daily"] != [30, 2, 0, 93.75] or len(data["upcoming"]) != 4
            or data["blocks"]["totals"]["rows"] != [["INR", 315000, 206000, 0, 109000, 0]]):
        raise RuntimeError("Check the demo accounting setup and registers. Discard this test database.")
    config.set_bool(done, True)
    root.cr.commit()
    print("Green Valley ready. 32 students, 30 present, INR 206000 paid and 109000 due on 27 Dec 2026.")


build(env)
