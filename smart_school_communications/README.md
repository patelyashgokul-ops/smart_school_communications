# School Management System | Odoo 20.0.1.2.1

Install **School Management System** once. Odoo loads eight technical components under the School menu. The existing entry point stays `smart_school_communications` so the previous installation and record identifiers remain usable. The interface and store page are in English. The illustrated Gujarati walkthrough is in `docs/Smart-School-Setup-GU.pdf`.

## First visit to School → Dashboard

Select the intended company. A Principal and a School administrator can both see the overview before setup. No invoices or attendance entries are created. Only a School administrator can select **Create academic year**. Enter Name, Date Start and Date End. Choose **Open** when the school is ready, then **Save**. The dashboard reloads and offers **Set up classes** if there are no sections yet. A Principal with the original view open can click **Refresh dashboard**.

## Dashboard update from 20.0.1.2.0

See [the Gujarati instructions](docs/Dashboard-Fix-GU.md). For an unmodified 20.0.1.2.0 installation with all eight components installed, only `smart_school` (School Dashboard) and `smart_school_communications` (School Management System) have changed. The other six stay at 20.0.1.2.0.

Back up the database, filestore, configuration and custom add-ons. Try this first on a staging copy. Stop Odoo, replace those two folders in your existing add-ons directory, then upgrade both using your own configuration, database name and Odoo Python environment. From the directory with odoo-bin, run the following command once.

```sh
python odoo-bin -c "path/to/odoo.conf" -d DB_NAME -u smart_school,smart_school_communications --stop-after-init
```

Alternatively, restart Odoo with the replacement files, update the Apps list with developer mode enabled, remove the default Apps filter, and upgrade **School Dashboard** and **School Management System**. Do not uninstall. Restart the normal server, use Ctrl+F5 and open School → Dashboard. If an earlier version or custom modifications are installed, compare your files before following the full upgrade procedure below.

## Install in a new database

1. Use an Odoo 20 Community server with custom Python add-ons, PostgreSQL and a compatible system environment. The test host ran Python 3.12, PostgreSQL 16.2 and WeasyPrint 70.0. Install Pango and fonts for the scripts and currency symbols your school uses. Enterprise, hosted platforms, production loads and other Odoo versions have not been validated.
2. Extract all eight add-on folders side by side under the same custom add-ons directory. Keep each technical name unchanged and include their parent in addons_path. Use Odoo’s Python environment from that directory.

```sh
python -m pip install -r smart_school_portal/requirements.txt XlsxWriter
python -c "import xlsxwriter; from weasyprint import HTML; assert HTML(string='School').write_pdf().startswith(b'%PDF')"
```

3. With your staging configuration, restart and update Apps List, then activate School Management System. Alternatively, with the normal server stopped, run the installation command below. Replace school_staging with your own test database name and pass your configuration path if needed. Restart Odoo after the command exits.

```sh
odoo -d school_staging -i smart_school_communications --stop-after-init
```

4. Assign the School administrator role to the person configuring the school. Select only the intended company and go to **School → Configuration → School setup**. A new database starts without sample pupils or invoices. School → Dashboard opens the overview even before there is an academic year. The remaining components are available as technical modules outside the Apps filter.

## Upgrade the existing complete eight-module bundle

Back up the database, matching filestore, configuration and prior custom code together. Restore a staging copy and preserve any local edits. Stop the usual service and replace all eight add-on directories. Keep a single copy of each technical name. Confirm the Python and system dependencies and run the following update on the staging copy.

```sh
odoo -d school_staging -u smart_school_core,smart_school_academics,smart_school_services,smart_school_fees,smart_school_operations,smart_school_portal,smart_school,smart_school_communications --stop-after-init
```

Restart, reload the browser and check admission numbers, enrollments, balances, published results and guardian permissions for an existing child in both years. Compare the counts with the pre-upgrade copy. Check the setup and dashboard menus. If the update fails, restore the matching code, database and filestore together. Technical modules already installed must stay installed. Do not uninstall a dependency to change how it appears in the Apps list.

## Where to start

| Need | File or menu |
| --- | --- |
| First setup and CSV sample columns | School → Configuration → School setup and docs/OPERATIONS.md |
| Staff permissions and support | docs/OPERATIONS.md |
| Application and guardian records | smart_school_core/README.md |
| Classes, fees, bus routes and promotion | smart_school_operations/README.md |
| Portal access and downloads | smart_school_portal/README.md |
| Dashboard, reports and payment visibility | smart_school/README.md |
| QA results and a disposable demo | QA.md |
| Store preview with local images | static/description/index.html |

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

This release uses in-portal publication. It sends no external messages, accepts no homework file uploads and provides no public certificate lookup. The UI and certificate templates are in English. The operator guide is in Gujarati.
