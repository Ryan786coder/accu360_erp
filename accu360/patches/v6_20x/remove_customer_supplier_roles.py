from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("buying", "doctype", "request_for_quotation_supplier")
	daffy.reload_doc("buying", "doctype", "request_for_quotation_item")
	daffy.reload_doc("buying", "doctype", "request_for_quotation")
	daffy.reload_doc("projects", "doctype", "timesheet")
	
	for role in ('Customer', 'Supplier'):
		daffy.db.sql('''delete from `tabHas Role`
			where role=%s and parent in ("Administrator", "Guest")''', role)

		if not daffy.db.sql('select name from `tabHas Role` where role=%s', role):

			# delete DocPerm
			for doctype in daffy.db.sql('select parent from tabDocPerm where role=%s', role):
				d = daffy.get_doc("DocType", doctype[0])
				d.permissions = [p for p in d.permissions if p.role != role]
				d.save()

			# delete Role
			daffy.delete_doc_if_exists('Role', role)
