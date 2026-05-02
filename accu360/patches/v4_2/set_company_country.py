# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import print_function, unicode_literals
import daffy

def execute():
	country = daffy.db.get_single_value("Global Defaults", "country")
	if not country:
		print("Country not specified in Global Defaults")
		return

	for company in daffy.db.sql_list("""select name from `tabCompany`
		where ifnull(country, '')=''"""):
		daffy.db.set_value("Company", company, "country", country)
