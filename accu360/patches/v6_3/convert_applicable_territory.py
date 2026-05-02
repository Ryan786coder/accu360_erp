from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("stock", "doctype", "price_list_country")
	daffy.reload_doc("accounts", "doctype", "shipping_rule_country")
	daffy.reload_doctype("Price List")
	daffy.reload_doctype("Shipping Rule")
	daffy.reload_doctype("shopping_cart", "doctype", "shopping_cart_settings")

	# for price list
	countries = daffy.db.sql_list("select name from tabCountry")

	for doctype in ("Price List", "Shipping Rule"):
		for at in daffy.db.sql("""select name, parent, territory from `tabApplicable Territory` where
			parenttype = %s """, doctype, as_dict=True):
			if at.territory in countries:
				parent = daffy.get_doc(doctype, at.parent)
				if not parent.countries:
					parent.append("countries", {"country": at.territory})
				parent.save()


	daffy.delete_doc("DocType", "Applicable Territory")
