from __future__ import unicode_literals
import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	daffy.reload_doc("setup", "doctype", "company")
	if daffy.db.has_column('Company', 'sales_target'):
		rename_field("Company", "sales_target", "monthly_sales_target")
