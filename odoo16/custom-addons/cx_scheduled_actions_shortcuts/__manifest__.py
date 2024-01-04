{
    "name": "Leave Notification",
    "version": "16.0.1.0.0",
    "summary": "Leave Notification",
    "author": "Nexus Incorporation Pvt. Ltd.",
    "license": "LGPL-3",
    "category": "Productivity",
    "website": "https://nexusgurus.com",
    "description": """
        Leave Notification
    """,
    "depends": ["base_setup","hr","hr_holidays","hr_employee_service"],
    "assets": {
        "web.assets_backend": {
            "/cx_scheduled_actions_shortcuts/static/src/js/systray/systray.js",
            "/cx_scheduled_actions_shortcuts/static/src/xml/systray/systray.xml",

        },
    },
    "installable": True,
    "application": False,
}
