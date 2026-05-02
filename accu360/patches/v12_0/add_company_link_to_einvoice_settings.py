from __future__ import unicode_literals
import daffy

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company or not daffy.db.count('E Invoice User'):
		return

	daffy.reload_doc("regional", "doctype", "e_invoice_user")
	for creds in daffy.db.get_all('E Invoice User', fields=['name', 'gstin']):
		company_name = daffy.db.sql("""
			select dl.link_name from `tabAddress` a, `tabDynamic Link` dl
			where a.gstin = %s and dl.parent = a.name and dl.link_doctype = 'Company'
		""", (creds.get('gstin')))
		if company_name and len(company_name) > 0:
			daffy.db.set_value('E Invoice User', creds.get('name'), 'company', company_name[0][0])