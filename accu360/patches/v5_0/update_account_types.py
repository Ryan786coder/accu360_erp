# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	for company in daffy.db.get_all("Company"):
		company = daffy.get_doc("Company", company.name)

		match_types = ("Stock Received But Not Billed", "Stock Adjustment", "Expenses Included In Valuation",
			"Cost of Goods Sold")

		for account_type in match_types:
			account_name = "{0} - {1}".format(account_type, company.abbr)
			current_account_type = daffy.db.get_value("Account", account_name, "account_type")
			if current_account_type != account_type:
				daffy.db.set_value("Account", account_name, "account_type", account_type)

		company.set_default_accounts()
