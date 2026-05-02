from __future__ import unicode_literals
import daffy

def execute():
	daffy.db.sql("""UPDATE `tabDynamic Link` SET link_doctype = 'Lead' WHERE link_doctype = 'Load'""")
