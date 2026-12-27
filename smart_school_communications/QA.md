# School Management System 20.0.1.3.1 | Dashboard navigation

The following checks ran locally with Odoo Community 20.0-20261227, PostgreSQL 16.2 and fictional school records. Each row repeats the same 108 tests.

| Scenario | Passed | Failures | Errors |
| --- | ---: | ---: | ---: |
| Populated database upgrade | 108 | 0 | 0 |
| New installation | 108 | 0 | 0 |
| Upgrade after installation | 108 | 0 | 0 |

The additional assessment tests check quiz and regular exam selection, marks, approval, publishing, correction history and exclusion from the final exam selector.

## Browser verification

1. Upgrade School Academics, School Dashboard and School Management System on a copy with no school year. Sign in as an administrator with School billing. At 1228 × 614 verify all nine sidebar destinations open their intended Odoo lists. Use Back to return. Verify the four overview cards and the mobile Parent portal shortcut.
2. Repeat navigation as a principal and a school administrator without billing access. Fees offers setup guidance or a sample report. No individual live bill is exposed. Test Reports and exports before setup.
3. With each role select View demo. Check student roll, attendance, fees, quizzes, exams, results, timetable, events and family preview. Exit to the original dashboard with no year.
4. With real Odoo records in the fictional school select a class. Verify all nine destinations, class restoration on Back and separate defaults in the New forms for quizzes and exams. Check the daily and fee cards, result report, chart points, downloads, school setup, admission and event forms, earlier year and family portal.
5. On the populated test copy the selected class had 32 students, 14 registers, nine billing runs, seven periods and four events. Earlier-year student reports and the guardian's certificate download remained available.

Use the current README for installation and upgrade steps. The following sections document earlier versions.

---

# School Management System 20.0.1.3.0 | Green Valley release checks

On 27 December 2026 the same 106 tests passed in each scenario using local Odoo Community 20.0-20261227 and PostgreSQL 16.2. No live school data was used.

| Scenario | Passed | Failures | Errors |
| --- | ---: | ---: | ---: |
| Upgrade a populated 20.0.1.2.1 copy | 106 | 0 | 0 |
| Install the app in a fresh database | 106 | 0 | 0 |
| Upgrade that installation | 106 | 0 | 0 |

Four preview tests cover the two school snapshots, assignment of class and date filters, family history, invalid inputs, management-only access, totals and unchanged counts of school and accounting records.

- In Chromium on a database without a school year, both a Principal and a School administrator opened View demo, saw the 32- and 602-pupil examples, paged through students, viewed a family summary, filtered a class, checked the timetable, events, attendance and results, and exited back to the empty company. The main overview fit widths of 320, 390, 1088 and 1440 pixels.
- On a populated database the normal setup actions, year and class filters, downloads, admissions, principal view and family portal were tested again.
- In a separate disposable installation with native demo data, the optional script produced 32 students, 30 present, INR 206,000 paid, INR 109,000 due and four upcoming events on 27 December 2026. A second invocation skipped creation. The 602-pupil snapshot is available in the preview only.
- For the optional fixture follow the current README. Earlier release notes below are historical and describe the smaller development fixtures in isolation.

---

# School Management System 20.0.1.2.1 | Dashboard checks

On 27 December 2026 the same set of 102 automated tests passed on Odoo Community 20.0-20261227 in each of the following local scenarios. All school records used in the checks were fictional.

| Scenario | Passed | Failures | Errors |
| --- | ---: | ---: | ---: |
| Upgrade a populated copy of 20.0.1.2.0 | 102 | 0 | 0 |
| Install the app on a new database | 102 | 0 | 0 |
| Upgrade the new installation | 102 | 0 | 0 |

Two new cases check that the active company's empty overview works for both management roles without creating records or using a second company's data, and that creating the first year switches the overview to that year.

## Browser checks for the first visit

- Reproduced **School reports → Start with an academic year** on 20.0.1.2.0. Updated only School Dashboard and School Management System on the copy with no academic year.
- Opened the dashboard in Chromium as a Principal and a School administrator. Both saw the overview, four cards and the empty chart before a year existed. Verified the overview fit at widths of 320, 390, 1088, 1440 and 1558 pixels. Year-specific reports were disabled.
- Confirmed that the first-year creation button appeared only for the administrator. Closed the dialog once without saving, reopened it, saved an open year, saw the year selected automatically and reached the class setup checklist. The Principal could refresh the open dashboard and see the year.
- Retested the populated dashboard, setup, report downloads and family portal with the earlier and later school years.

The tests ran in a local test environment. Check the actual Windows service, configuration, database name, version and role assignments before deployment.

---

# School Management System 20.0.1.2.0 | Release checks

On 27 December 2026, release checks ran on local Odoo 20.0-20261227 Community with PostgreSQL 16.2, Python 3.12 and WeasyPrint 70. The school and all transactions were fictional.

| Scenario | Passed | Failures | Errors |
| --- | ---: | ---: | ---: |
| Update all eight components on a populated Step 9 copy | 100 | 0 | 0 |
| Install School Management System in a new database | 100 | 0 | 0 |
| Upgrade the eight components on that installation | 100 | 0 | 0 |

This repeats the same set of 100 tests three times. The set includes 18 admission, 26 operations, 15 parent portal, 13 management, 16 communications, 6 overview and 6 school setup tests. The setup cases cover role access, active company, year selection, planned and open states, assignment and period coverage, and all four configuration templates using Odoo ORM imports.

## Additional checks

- Two applications competed for the final seat in a separate database. One enrollment was confirmed and the other application was waitlisted. Two concurrent requests for the same installment returned a single draft invoice.
- The Apps registry contained eight installed components and one main application. Odoo rendered the eight local descriptions and resolved all their images. A normal installation had no sample enrollments or bills. The listing and Odoo's rendered version were checked at 320, 390 and 1280 pixels.
- In local Chromium, the checklist displayed eight checks met for the current example and six for the earlier year. All eight list actions and returns worked. The four CSV downloads matched the packaged files. Returning to the dashboard preserved the selected year.
- Browser checks covered the 7/14-day switch, report and class filters, PDF and Excel downloads, receipt visibility, admission and event forms, timetable, guardian administration and principal review. Guardian accounts were checked for child and year switching, intended homework and notice visibility, and certificate download. Browser viewports included 320, 390 and 1440 pixels.
- A fresh demo and its full upgrade both passed the sample scripts. Grade 7 retained 92% attendance and 440/500 marks. INR 30,000 billed less INR 20,000 paid left INR 10,000 outstanding. The Grade 8 invoice was independently outstanding at INR 35,000. The earlier report, receipt and certificate were available.

No live school, physical device, Enterprise instance, load capacity or marketplace acceptance was verified.

## Run the automated suite

Use isolated databases only. Configure the standard and custom add-ons paths, services and dependencies first. The accounting fixtures need a chart with an income account, a bank journal and a manual inbound method. Use these checks on disposable data.

```sh
TAGS="/smart_school_core:TestSchoolAdmission,/smart_school_operations:TestOperations,/smart_school_portal:TestFamilyPortal,/smart_school:TestDashboard,/smart_school_communications:TestCommunications,/smart_school:TestOverview,/smart_school:TestSchoolSetup"
MODS="smart_school_core,smart_school_academics,smart_school_services,smart_school_fees,smart_school_operations,smart_school_portal,smart_school,smart_school_communications"
odoo -d school_test_10 -i smart_school_communications --test-tags "$TAGS" --stop-after-init
odoo -d school_test_10 -u "$MODS" --test-tags "$TAGS" --stop-after-init
```

The optional concurrency scripts in smart_school_core/qa/seat_race.py and smart_school_operations/qa/invoice_race.py commit fictional records. They require separate disposable databases with the ss_core_race_ and ss5_race_ prefixes respectively.

## Optional demonstration

Run these commands from the parent of the eight module directories. Define MODS as above. Use a fresh demo database only. The scripts commit fictional school records, create users and invoices, and change test accounting settings. The demonstration uses class dates through 23 December 2026. No passwords or invitations are supplied.

```sh
odoo -d ss5_demo_release10 -i smart_school_communications --with-demo --stop-after-init
odoo shell -d ss5_demo_release10 < smart_school_operations/qa/grade_demo.py
odoo shell -d ss5_demo_release10 < smart_school_portal/qa/enable_demo.py
odoo shell -d ss5_demo_release10 < smart_school_communications/qa/board_demo.py
odoo -d ss5_demo_release10 -u "$MODS" --stop-after-init
odoo shell -d ss5_demo_release10 < smart_school_operations/qa/grade_demo.py
odoo shell -d ss5_demo_release10 < smart_school_portal/qa/enable_demo.py
odoo shell -d ss5_demo_release10 < smart_school_communications/qa/board_demo.py
```

In the disposable database, the administrator can assign a temporary local password to raj.patel@example.invalid to preview My School. The store illustrations use a larger separate fictional dataset.

| Child and year | Homework | Notices including announcements | Certificates |
| --- | ---: | ---: | ---: |
| Aarav, 2025-26 | 2 | 2 | 1 |
| Aarav, 2026-27 | 1 | 2 | 0 |
| Mira, 2026-27 | 1 | 1 | 0 |

In the later year, the two children share the classroom map exercise and the winter break announcement. Only Aarav has the science showcase invitation. His earlier science certificate remains under 2025-26.

