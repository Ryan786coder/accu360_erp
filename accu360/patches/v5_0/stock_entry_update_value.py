from __future__ import unicode_literals
import daffy

def execute():
	for d in daffy.db.get_all("Stock Entry"):
		se = daffy.get_doc("Stock Entry", d.name)
		se.set_total_incoming_outgoing_value()
		se.db_update()
