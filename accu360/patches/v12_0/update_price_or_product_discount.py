from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("accounts", "doctype", "pricing_rule")

	daffy.db.sql(""" UPDATE `tabPricing Rule` SET price_or_product_discount = 'Price'
		WHERE ifnull(price_or_product_discount,'') = '' """)
