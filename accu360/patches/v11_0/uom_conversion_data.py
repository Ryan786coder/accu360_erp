from __future__ import unicode_literals
import daffy, json

def execute():
	from accu360.setup.setup_wizard.operations.install_fixtures import add_uom_data

	daffy.reload_doc("setup", "doctype", "UOM Conversion Factor")
	daffy.reload_doc("setup", "doctype", "UOM")
	daffy.reload_doc("stock", "doctype", "UOM Category")

	if not daffy.db.a_row_exists("UOM Conversion Factor"):
		add_uom_data()
	else:
		# delete conversion data and insert again
		daffy.db.sql("delete from `tabUOM Conversion Factor`")
		try:
			daffy.delete_doc('UOM', 'Hundredweight')
			daffy.delete_doc('UOM', 'Pound Cubic Yard')
		except daffy.LinkExistsError:
			pass

		add_uom_data()
