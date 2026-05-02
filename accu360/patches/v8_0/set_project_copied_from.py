from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Project")
	
	daffy.db.sql('''
		UPDATE `tabProject`
		SET copied_from=name
		WHERE copied_from is NULL
	''')