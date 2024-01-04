# -*- coding: utf-8 -*-
{
    "name": "Sandwich Rule For HR Leave",
    "summary": """
        Calculate leave as per sandwich Rules.
    """,
    "description": """
        This module allows HR to apply Sandwich rule when employees apply
        for leave and is coming under the rule where employee has taken
        leave in midst of two working days.
    """,
    "author": "Nexus Incorporation Pvt. Ltd.",
    "maintainer": "Bipin Shrestha",
    "website": "http://nexusgurus.com",
    "license": "AGPL-3",
    "category": "Generic Modules/Human Resources",
    "version": "16.0.1.0.0",
    "depends": [
        "hr_holidays",
    ],
    "data": [
        "views/hr_leave.xml",
    ],
    "installable": True,
}
