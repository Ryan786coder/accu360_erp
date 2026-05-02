from __future__ import unicode_literals
import daffy
from accu360.regional.india.setup  import make_custom_fields

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		return

	daffy.reload_doc('hr', 'doctype', 'payroll_period')
	daffy.reload_doc('hr', 'doctype', 'employee_tax_exemption_declaration')
	daffy.reload_doc('hr', 'doctype', 'employee_tax_exemption_proof_submission')
	daffy.reload_doc('hr', 'doctype', 'employee_tax_exemption_declaration_category')
	daffy.reload_doc('hr', 'doctype', 'employee_tax_exemption_proof_submission_detail')

	daffy.reload_doc('accounts', 'doctype', 'tax_category')

	for doctype in ["Sales Invoice", "Delivery Note", "Purchase Invoice"]:
		daffy.db.sql("""delete from `tabCustom Field` where dt = %s
			and fieldname in ('port_code', 'shipping_bill_number', 'shipping_bill_date')""", doctype)

	make_custom_fields()

	daffy.db.sql("""
		update `tabCustom Field`
		set reqd = 0, `default` = ''
		where fieldname = 'reason_for_issuing_document'
	""")

	daffy.db.sql("""
		update tabAddress
		set gst_state_number=concat("0", gst_state_number)
		where ifnull(gst_state_number, '') != '' and gst_state_number<10
	""")
