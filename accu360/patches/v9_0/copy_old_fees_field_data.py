# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	# 'Schools' module changed to the 'Education'
	# daffy.reload_doc("schools", "doctype", "fees")
	daffy.reload_doc("education", "doctype", "fees")

	if "total_amount" not in daffy.db.get_table_columns("Fees"):
		return

	daffy.db.sql("""update tabFees set grand_total=total_amount where grand_total = 0.0""")