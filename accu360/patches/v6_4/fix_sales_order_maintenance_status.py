from __future__ import unicode_literals
import daffy

def execute():
	for doc in daffy.get_all("Sales Order", filters={"docstatus": 1,
		"order_type": "Maintenance"}):
		doc = daffy.get_doc("Sales Order", doc.name)
		doc.set_status(update=True)
