from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists("DocType", "Patient"):
		if 'company' in daffy.db.get_table_columns("Patient"):
			daffy.db.sql("alter table `tabPatient` drop column company")
