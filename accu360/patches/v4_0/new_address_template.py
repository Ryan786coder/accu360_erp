from __future__ import print_function, unicode_literals
import daffy

def execute():
	daffy.reload_doc("utilities", "doctype", "address_template")
	if not daffy.db.sql("select name from `tabAddress Template`"):
		try:
			d = daffy.new_doc("Address Template")
			d.update({"country":daffy.db.get_default("country") or
				daffy.db.get_value("Global Defaults", "Global Defaults", "country")})
			d.insert()
		except:
			print(daffy.get_traceback())

