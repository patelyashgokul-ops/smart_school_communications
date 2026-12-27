# First school day | 20.0.1.2.1

## Prepare the school

1. Select the school company. Check the contact address, local time zone, currency and the school’s numbering policy before creating student records. The setup checklist uses the active company. Lists outside the checklist may show records for other enabled companies. Select only the intended company during data entry.
2. Assign a School administrator and a separate Principal. Open **School → Configuration → School setup** or choose School setup on the dashboard. If there is no academic year, the administrator can also choose **Create academic year** on the dashboard and save the dates before selecting **Set up classes**.
3. Configure admission documents before staff start verification. Review year dates before adding classes. Opening the year enables admission confirmations. Closing a year freezes it. Complete pending corrections and promotions before closing.
4. Register teachers after giving each internal account the Teacher role. Link teachers to subjects and sections with effective dates. Add weekly slots and rooms.
5. Use a fictional student on a staging copy to test admission, attendance, an invoice and report publication. Grant portal access to a test contact and check the historical year from a separate browser session.

The checklist tracks eight milestones, ending with the first annual enrollment. The coverage checks require an assignment and a timetable period in each section, without verifying that the entire curriculum has been scheduled. An administrator must still review permission combinations, journal settings and guardian links.

## Sample imports

The dashboard component supplies four example files under `smart_school/static/samples`. Download them from the corresponding checklist items. These files contain configuration examples only. They do not create contact accounts or activate live years.

| File | Odoo list | Column mapping |
| --- | --- | --- |
| years.csv | Academic years | name → Name, date_start → Start date, date_end → End date |
| grades.csv | Grades | name → Name, sequence → Sequence |
| sections.csv | Class sections | name → Section, year_id → Academic year, grade_id → Grade, capacity → Capacity |
| subjects.csv | Subjects | name → Name, code → Code |

Use UTF-8 and YYYY-MM-DD dates. Replace sample values in a copy. Make the grade and year names in sections match the records exactly. Import years and grades first. Leave the year planned until an administrator has checked the dates and required documents. Choose the list’s Import records action, verify the field mapping, run Test and inspect the result before confirming. The CSVs have no external IDs. Use them once for new data. Do not re-import them to edit an existing school. Use Odoo’s editing workflow instead.

## Access by role

| Role | Responsibility |
| --- | --- |
| School administrator | Configuration, dashboard, registrar work, classes, timetable, school events and guardian permissions |
| Registrar | Verify admission documents, confirm approved admissions and transfer pupils |
| Principal | Independent admission approval, management reporting, attendance corrections, publication, promotion decisions and certificate issue or revocation |
| Teacher | Assigned classes, attendance, marks and homework |
| School billing | Invoicing and payment administration. This group includes Odoo Invoicing permissions. Management plus billing is required for named payments on the dashboard. |
| Transport coordinator | Routes, stops, trip capacity and assignments |
| Guardian | Portal contact with a valid school link and explicit academic or financial scope for each child |

## Verify the first enrollment

- Confirm the school’s year is open and the class has a seat. Create the application in Students → Applications and verify any required files. Have the separate principal approve. Confirm admission as the registrar.
- Check that the student has one admission number and one annual enrollment. Reopen the enrollment to review the placement and roll. The student should appear on the register for a scheduled day when the placement is active.
- Set up a chart of accounts, journals, account mappings, tax policy, currency and payment method with the school’s accounting team. Prepare an invoice, review and post it, then reconcile a payment. A draft or a payment that has not been applied does not settle the bill.
- Confirm a register and publish an approved exam. Invite the linked guardian from Odoo only after checking the intended contact and permissions. Sign in to My School. Confirm academic-only access and financial access separately.
- After promotion, compare both statements. Prior debt belongs to the earlier enrollment. Enter the next year’s fees separately. Verify the old report card, timetable dates, receipt, notices and certificate history.

## Support

For a reproducible issue, use the order’s support channel and provide the app version, Odoo build and edition, role, steps, expected outcome and observed outcome. Use a fictional record. Omit credentials, student evidence, real invoices, personal contacts and live database backups. Standard support covers advertised behavior and configuration guidance. Custom migration, new integrations, payroll, school-specific forms, server operation and training require a separately agreed scope.

The supplied portal is read-only for guardians. The package does not automate SMS or WhatsApp delivery, online fee collection, GPS tracking or biometric devices. It uses Odoo’s accounts and stores school data in the school's deployment. The school controls retention and who can download documents. Test access using the actual hosting setup, localizations and combined roles before deployment.
