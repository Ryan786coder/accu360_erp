from __future__ import unicode_literals
from daffy import _

def get_data():
	return [
		{
            "label": _("Gate Pass"),
            "items": [
                {
                    "type": "doctype",
                    "name": "Gate",
                    "label": _("Gate"),
                    "description": _("Gate Number"),
					"onboard": 1,
                },
                {
                    "type": "doctype",
                    "name": "Gate Pass Category",
                    "label": _("Gate Pass Category"),
                    "description": _("Gate Pass Category"),
                    "onboard": 1,
                },
                {
                    "type": "doctype",
                    "name": "Gate Pass",
                    "label": _("Gate Pass"),
                    "description": _("Gate Pass"),
                    "onboard": 1,
                }
            ]
        },
        {
            "label": _("Settings"),
            "items": [
                {
                    "type": "doctype",
                    "name": "Gate Pass Settings",
                    "label": _("Gate Pass Settings"),
                    "description": _("Settings"),
                    "onboard": 1,
                }
            ]
        }

	]
