from __future__ import unicode_literals

import daffy

def execute():
	daffy.reload_doctype("Account")
	daffy.reload_doctype("Cost Center")
	daffy.db.sql("update tabAccount set is_group = if(group_or_ledger='Group', 1, 0)")
	daffy.db.sql("update `tabCost Center` set is_group = if(group_or_ledger='Group', 1, 0)")
