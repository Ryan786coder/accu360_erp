from __future__ import unicode_literals
import daffy
import daffy.model

def execute():
	daffy.reload_doc("setup", "doctype", "item_group")
	daffy.reload_doc("stock", "doctype", "item")
	daffy.reload_doc("setup", "doctype", "sales_partner")
	
	try:
		daffy.model.rename_field("Item Group", "parent_website_sitemap", "parent_website_route")
		daffy.model.rename_field("Item", "parent_website_sitemap", "parent_website_route")
		daffy.model.rename_field("Sales Partner", "parent_website_sitemap",
			 "parent_website_route")
	except Exception as e:
		if e.args[0]!=1054:
			raise
