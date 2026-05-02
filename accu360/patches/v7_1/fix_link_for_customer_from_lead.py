from __future__ import unicode_literals
import daffy

def execute():
	for c in daffy.db.sql('select name from tabCustomer where ifnull(lead_name,"")!=""'):
		customer = daffy.get_doc('Customer', c[0])
		customer.update_lead_status()