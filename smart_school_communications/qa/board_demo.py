"""Run in Odoo shell only on a disposable ss5_demo_ database after the Step 5 and 6 fixtures."""
from odoo.addons.smart_school_communications.controllers import board
from odoo.addons.smart_school_portal.family import Family


def prepare(root):
    if not root.cr.dbname.startswith("ss5_demo_"):
        raise RuntimeError("Use a separate ss5_demo_ database with fictional school records.")
    old = root.ref("smart_school_core.aarav").enrollment_id
    partner = root.ref("smart_school_core.guardian_raj")
    if (not old or old.student_id.admission_no != "GV-0001"
            or partner.email != "raj.patel@example.invalid" or old.company_id != root.company):
        raise RuntimeError("Load the fictional Grade 7 and 8 demonstration first.")
    new = old.student_id.enrollment_ids.filtered(lambda e: e.previous_id == old)
    sibling = root["school.enrollment"].search([
        ("student_id.name", "=", "Mira Patel"), ("year_id", "=", new.year_id.id),
        ("billing_partner_id", "=", partner.id)])
    new.ensure_one()
    sibling.ensure_one()

    def person(code):
        user = root["res.users"].search([("login", "=", code + "@example.invalid")])
        return user.ensure_one()

    teacher, head, manager = [person("ss5.demo." + role) for role in ("teacher", "principal", "admin")]
    parent = person("raj.patel")
    work = root["school.homework"].with_user(teacher)
    notices = root["school.notice"].with_user(head)
    docs = root["school.certificate"].with_user(manager)
    if not root["school.homework"].search_count([]):
        if root["school.notice"].search_count([]) or root["school.certificate"].search_count([]):
            raise RuntimeError("Use an empty communications demo.")
        classes = root["school.teaching.assignment"].search([("section_id", "=", old.section_id.id)])
        maths = classes.filtered(lambda a: a.subject_id.name == "Mathematics").ensure_one()
        science = classes.filtered(lambda a: a.subject_id.name == "Science").ensure_one()
        maths8 = root["school.teaching.assignment"].with_user(manager).create({
            "section_id": new.section_id.id, "teacher_id": maths.teacher_id.id,
            "subject_id": maths.subject_id.id, "date_from": new.year_id.date_start, "date_to": new.year_id.date_end})

        def homework(ref, day, due, title, body):
            work.create(dict(assignment_id=ref.id, day=day, due_date=due, name=title, body=body)).action_publish()

        def notice(e, day, scope, title, body):
            values = dict(year_id=e.year_id.id, day=day, scope=scope, name=title, body=body)
            if scope == "section":
                values["section_id"] = e.section_id.id
            if scope == "student":
                values["enrollment_id"] = e.id
            notices.create(values).action_publish()

        homework(maths, "2025-09-01", "2025-09-05", "Fractions in the kitchen",
                 "Choose a recipe for four people. Rewrite the ingredient list for six and show each calculation in your notebook.")
        homework(science, "2025-09-02", "2025-09-08", "Observe a growing seed",
                 "Draw your seedling on days 1, 3 and 5. Label the root and stem, then record the height in millimetres.")
        homework(maths8, "2026-12-23", "2027-01-04", "A map of the classroom",
                 "Draw the classroom to scale and calculate the area of the floor. Show the scale and units on your drawing.")
        notice(old, "2025-09-01", "school", "School library week",
               "The library will stay open until 4 pm from 8 to 12 September. Families are welcome to visit after school.")
        notice(old, "2025-09-03", "section", "Parent–teacher meeting",
               "Meet the Grade 7-A class teacher in Room 12 on 6 September at 10 am. Please bring the student diary.")
        notice(new, "2026-12-21", "school", "Winter break",
               "Classes resume on 4 January. The school office will reopen at 9 am on the same day.")
        notice(new, "2026-12-22", "student", "Science showcase invitation",
               "Aarav has been selected to present his rainwater collection project. Please confirm participation with the class teacher by 30 December.")
        cert = docs.create(dict(enrollment_id=old.id, kind="achievement",
                                details="Recognized for an outstanding science exhibit on the conservation of rainwater at the annual school exhibition."))
        cert.with_user(head).action_issue()
    family = Family(parent.with_user(parent).env)
    for enrollment, expected in [(old, (2, 2, 1)), (new, (1, 2, 0)), (sibling, (1, 1, 0))]:
        data = board(family.select(enrollment.student_id.id, enrollment.year_id.id))
        assert tuple(len(data[key]) for key in ("work", "notices", "docs")) == expected
    assert docs.search_count([("enrollment_id", "=", old.id), ("state", "=", "issued")]) == 1
    root.cr.commit()
    print("PASS Grade 7 and 8 publications, sibling audience and one historical certificate")


prepare(env)
