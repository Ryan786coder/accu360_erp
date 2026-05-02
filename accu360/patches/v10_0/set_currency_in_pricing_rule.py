from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Pricing Rule")

	currency = daffy.db.get_default("currency")
	for doc in daffy.get_all('Pricing Rule', fields = ["company", "name"]):
		if doc.company:
			currency = daffy.get_cached_value('Company',  doc.company,  "default_currency")

		daffy.db.sql("""update `tabPricing Rule` set currency = %s where name = %s""",(currency, doc.name))
