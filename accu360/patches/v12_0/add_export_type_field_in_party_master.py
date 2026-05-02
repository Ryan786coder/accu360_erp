from __future__ import unicode_literals
import daffy
from accu360.regional.india.setup import make_custom_fields

def execute():

	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		return

	make_custom_fields()

	daffy.reload_doctype('Tax Category')
	daffy.reload_doctype('Sales Taxes and Charges Template')
	daffy.reload_doctype('Purchase Taxes and Charges Template')

	# Create tax category with inter state field checked
	tax_category =  daffy.db.get_value('Tax Category', {'name': 'OUT OF STATE'}, 'name')

	if not tax_category:
		inter_state_category = daffy.get_doc({
			'doctype': 'Tax Category',
			'title': 'OUT OF STATE',
			'is_inter_state': 1
		}).insert()

		tax_category = inter_state_category.name

	for doctype in ('Sales Taxes and Charges Template', 'Purchase Taxes and Charges Template'):
		if not daffy.get_meta(doctype).has_field('is_inter_state'): continue

		template = daffy.db.get_value(doctype, {'is_inter_state': 1, 'disabled': 0}, ['name'])
		if template:
			daffy.db.set_value(doctype, template, 'tax_category', tax_category)

		daffy.db.sql("""
			DELETE FROM `tabCustom Field`
			WHERE fieldname = 'is_inter_state'
			AND dt IN ('Sales Taxes and Charges Template', 'Purchase Taxes and Charges Template')
		""")


