from __future__ import unicode_literals
from daffy import _

def get_data():
	return [
		{
            "label": _("Reports"),
            "items": [
               {
			"type": "report",
			"is_query_report": True,
			"name": "Material Requirements Planning",
			"doctype": "Work Order"
		},
            ]
        }]
