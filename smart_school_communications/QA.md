# Step 8 testing and demonstration

Tested 27 December 2026 on Odoo 20.0-20261227 Community with Python 3.12, PostgreSQL 16.2 and WeasyPrint 70.0, using fictional data locally.

| Run | Result |
| --- | --- |
| Add the eighth module to a copy of the populated Step 7 school, then update all eight | 88 passed, 0 failures, 0 errors |
| Install smart_school_communications and its dependencies on a fresh database | 88 passed, 0 failures, 0 errors |
| Upgrade all eight on that fresh installation | 88 passed, 0 failures, 0 errors |

These runs repeat the same 18 admissions, 26 operations, 15 family portal, 13 dashboard and 16 communications tests. The new tests include class, school and individual recipients, original recipients after a transfer, draft visibility, expiry, withdrawal, teaching permissions, issue and revocation, locked certificate data, two pupils in a class, a sibling in another class, finance-only contacts, expired guardian links, cross-company boundaries, a real promotion batch and HTTP PDF downloads.

## Automated checks

Use separate test databases. The full accounting scenario requires a test income account, a bank journal and a manual payment method. The Odoo configuration should include the custom and standard add-ons paths.

```sh
TAGS="/smart_school_core:TestSchoolAdmission,/smart_school_operations:TestOperations,/smart_school_portal:TestFamilyPortal,/smart_school:TestDashboard,/smart_school_communications:TestCommunications"
MODS="smart_school_core,smart_school_academics,smart_school_services,smart_school_fees,smart_school_operations,smart_school_portal,smart_school,smart_school_communications"
odoo -d school_test_08 -i smart_school_communications --test-tags "$TAGS" --stop-after-init
odoo -d school_test_08 -u "$MODS" --test-tags "$TAGS" --stop-after-init
```

## Optional demonstration

The script in qa/board_demo.py commits fictional homework, notices and one certificate. It sends no invitations, creates no passwords and has no effect during normal installation. Use only on a disposable database whose name begins with ss5_demo_. The lower-stage Grade 7/8 fixture posts example accounting entries. Keep this demonstration separate from the automated suite because the latter can advance numbering sequences.

For a fresh demo, install with demo data in an empty database. Run the Grade 7/8 and guardian setup scripts once, then run the board script. Skip the first three commands on an already prepared Step 7 fixture with this eighth add-on installed. Replace the database name with that fixture's name. Run the commands from the directory containing all eight folders.

```sh
odoo -d ss5_demo_board08 -i smart_school_communications --with-demo --stop-after-init
odoo shell -d ss5_demo_board08 < smart_school_operations/qa/grade_demo.py
odoo shell -d ss5_demo_board08 < smart_school_portal/qa/enable_demo.py
odoo shell -d ss5_demo_board08 < smart_school_communications/qa/board_demo.py
odoo -d ss5_demo_board08 -u smart_school_communications --stop-after-init
odoo shell -d ss5_demo_board08 < smart_school_communications/qa/board_demo.py
```

The last three commands were checked on a populated copy of the earlier fixture. The script verified the same family counts before and after reloading the module. The school clock must be on or after 23 December 2026 for these example class dates. School and staff names, certificate number and issue date can differ from the illustrated guide. Use the existing fictional portal user with a password assigned locally by the test administrator.

| Child and year | Homework | Notices including announcements | Certificates |
| --- | ---: | ---: | ---: |
| Aarav, 2025-26 | 2 | 2 | 1 |
| Aarav, 2026-27 | 1 | 2 | 0 |
| Mira, 2026-27 | 1 | 1 | 0 |

In the later year, the two children share the classroom map exercise and the winter break announcement. Only Aarav has the science showcase invitation. His earlier science certificate remains under 2025-26.

## Browser checks and remaining scope

In local Chromium the staff forms were used to publish homework, a class notice and a school announcement, withdraw homework, issue a certificate, download the PDF and revoke it with a reason. The parent portal was checked at 1376 and 390 CSS pixels, including the child and year switchers and a one-page certificate downloaded over HTTP.

These are same-release installation and update checks on Community. They do not certify a migration across Odoo versions, Enterprise, a physical device, school-specific print requirements, load capacity or a live customer deployment. The demo does not submit an app to a marketplace or send messages to real people.
