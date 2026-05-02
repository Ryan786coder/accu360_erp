from __future__ import unicode_literals
import daffy

def execute():
	for e in daffy.db.sql_list("""select name from tabEvent where
		repeat_on='Every Year' and ref_type='Employee'"""):
		daffy.delete_doc("Event", e, force=True)
