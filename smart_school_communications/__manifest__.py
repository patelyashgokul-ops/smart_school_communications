{
    "name": "Smart School - Homework, Notices and Certificates",
    "version": "20.0.1.1.0",
    "author": "Smart School Project",
    "category": "Education",
    "summary": "Class homework, school announcements and individual certificate history on My School",
    "license": "OPL-1",
    "depends": ["smart_school", "smart_school_portal", "smart_school_academics"],
    "external_dependencies": {"python": ["weasyprint"]},
    "data": [
        "security/ir.access.csv",
        "data/sequence.xml",
        "views/staff.xml",
        "views/portal.xml",
        "views/document.xml",
    ],
    "assets": {
        "web.assets_frontend": ["smart_school_communications/static/src/updates.css"],
    },
    "application": True,
    "installable": True,
}
