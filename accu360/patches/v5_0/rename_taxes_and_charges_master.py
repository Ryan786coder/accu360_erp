from __future__ import unicode_literals
import daffy


def execute():
	if daffy.db.table_exists("Sales Taxes and Charges Master"):
		daffy.rename_doc("DocType", "Sales Taxes and Charges Master",
			"Sales Taxes and Charges Template")
		daffy.delete_doc("DocType", "Sales Taxes and Charges Master")

	if daffy.db.table_exists("Purchase Taxes and Charges Master"):
		daffy.rename_doc("DocType", "Purchase Taxes and Charges Master",
			"Purchase Taxes and Charges Template")
		daffy.delete_doc("DocType", "Purchase Taxes and Charges Master")
