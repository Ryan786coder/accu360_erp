from __future__ import unicode_literals
import daffy, json

def execute():
	from accu360.setup.setup_wizard.operations.install_fixtures import add_uom_data

	daffy.reload_doc("setup", "doctype", "UOM Conversion Factor")
	daffy.reload_doc("setup", "doctype", "UOM")
	daffy.reload_doc("stock", "doctype", "UOM Category")

	add_uom_data()