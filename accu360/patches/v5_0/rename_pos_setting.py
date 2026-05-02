from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("POS Setting"):
		daffy.rename_doc("DocType", "POS Setting", "POS Profile")
