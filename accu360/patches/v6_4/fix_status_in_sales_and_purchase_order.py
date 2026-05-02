from __future__ import unicode_literals
import daffy

def execute():
	for doctype in ("Sales Order", "Purchase Order"):
		for doc in daffy.get_all(doctype, filters={"docstatus": 1}):
			doc = daffy.get_doc(doctype, doc.name)
			doc.set_status(update=True)
