from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('System Settings')
	companies = daffy.db.sql("""select name, country
		from tabCompany order by creation asc""", as_dict=True)
	if companies:
		daffy.db.set_value('System Settings', 'System Settings', 'setup_complete', 1)

	for company in companies:
		if company.country:
			daffy.db.set_value('System Settings', 'System Settings', 'country', company.country)
			break


