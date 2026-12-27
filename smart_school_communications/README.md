# Smart School | Complete Odoo 20 bundle, release 20.0.1.1.0

The ZIP contains all eight add-ons for one School application. For a new installation activate **Smart School - Homework, Notices and Certificates** (`smart_school_communications`). Its dependencies install the remaining components, including the updated `smart_school` dashboard. There is no ninth add-on. The overview uses the installed school's own company, school years, students and accounting records. The illustrative campus and fonts are bundled locally.

## Updating the previous eight-add-on bundle

If the exact 20.0.1.0.0 Step 8 release is already installed, back up the database, filestore and custom code and test on a restored copy first. Stop the normal Odoo server. Replace the complete `smart_school` and `smart_school_communications` directories with the copies in this archive. The other six directories are unchanged. Merge any local modifications separately. Update both modules in the test database, restart Odoo and refresh the browser.

```sh
odoo -d school_staging -u smart_school,smart_school_communications --stop-after-init
```

Open **School → Dashboard** as a principal or school administrator. Read `smart_school/README.md` for the reporting definitions, payment access rules and event calendar. The original Step 8 QA notes describe the communications milestone. See `smart_school/QA.md` for the combined release checks.

## Installation

1. Use a host that accepts custom Python add-ons, system fonts, Pango and Python dependencies. Back up the database and filestore. Test a restored copy before changing an operating school.
2. Extract all eight directories as siblings under a custom addons path. Keep a single copy of each module. Use the Odoo Python environment and the parent directory of the unpacked folders to install and check dependencies.

```sh
python -m pip install -r smart_school_portal/requirements.txt
python -c "import xlsxwriter; from weasyprint import HTML; assert HTML(string='School').write_pdf().startswith(b'%PDF')"
```

3. Include the custom directory alongside the standard paths in the Odoo configuration. Restart the server and update Apps List. Activate the new application. The equivalent first installation command is shown below. Replace the database name with the name of the staging copy.

```sh
odoo -d school_staging -i smart_school_communications --stop-after-init
```

4. For a later update of an already installed eight-module suite, use the following command with the normal server stopped, then restart and reload the browser.

```sh
odoo -d school_staging -u smart_school_core,smart_school_academics,smart_school_services,smart_school_fees,smart_school_operations,smart_school_portal,smart_school,smart_school_communications --stop-after-init
```

5. Set up the school company and time zone, an open school year, classes, students and teaching assignments. See the earlier add-on guides for admissions, staff, finance and parent account setup. A normal installation creates no example transactions. QA.md contains the optional demonstration steps.

## Staff workflow

| Function under School → Communications | Who can use it | What it does |
| --- | --- | --- |
| Homework | Assigned teacher, principal or school administrator | Choose a class teaching assignment, class date, due date, title and instructions. Publish to the class roll. Teachers only see their own assignments and a recipient count. |
| Notice board | Principal or school administrator | Choose Class notice for a section or Individual notice for a single enrollment. Set Show through for an optional inclusive end date. |
| School announcements | Principal or school administrator | Publish a message to the selected school year across every section with a placement on the class date. |
| Certificates | Principal or school administrator | Prepare a draft using the exact annual enrollment. Only a principal can issue or revoke. Both roles can inspect and print issued documents. |

Use the class date to define the intended audience. It must be within the open school year. Future class rolls cannot be published. Publishing immediately stores the set of enrolled students active on that date. Later transfers, promotions and admissions do not rewrite the list. Check Recipient count after publication. The roster is available to management only. Withdraw removes an item from the portal and keeps the staff audit record. Publish a fresh draft for corrections. Notices without an end date stay in the corresponding year. Homework stays available after the due date. The date does not imply that an assignment was submitted or graded.

## Certificates

Select the student's enrollment for the year being certified. Supported titles are Enrollment certificate, Certificate of achievement, Certificate of participation and Conduct certificate. Add a precise statement of up to 450 characters and six lines. Only the enrollment certificate can omit the statement. Review spelling and placement before issue. The class comes from the latest placement that had started by the issue date. Staff can issue a retrospective document for a completed enrollment.

Issue assigns a permanent number from the shared school.certificate sequence, with default prefix CERT-. The issuing school, student, enrollment year, class, roll, statement, principal and issue date are captured at issue. The PDF uses the stored values. It includes space for a signature and school seal. No electronic signature is added. Check print layout, local fonts and school-specific wording before use.

The Certificates tab in the student form lists records across years. A principal can revoke an issued document with an internal reason. Guardians retain the number and revoked status in the original year. The download stops working immediately. Files already downloaded or printed cannot be withdrawn. Create a fresh certificate for a replacement. The original remains in the history.

## Family workflow and limits

Use the existing authenticated portal contact. Enable Academic access on the valid guardian link. Select My School, choose the child and year, then open School updates. Family accounts can read classwork, notices and announcements and download the selected enrollment's issued certificates. A finance-only contact does not receive these features. The portal checks the guardian relationship again on every page and download. Each notice is stored once per enrollment audience, so both eligible guardians of the same child see it.

This release uses in-portal publication. It sends no external messages, accepts no homework file uploads and provides no public certificate lookup. The UI and certificate templates are in English. The operator guide is in Gujarati. The author and OPL-1 manifest values follow the earlier development releases and need confirmation before distribution. No store submission is included.
