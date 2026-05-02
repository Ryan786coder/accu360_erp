# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import daffy.permissions

def execute():
	for user in daffy.db.sql_list("select distinct parent from `tabHas Role` where role='Employee'"):
		# if employee record does not exists, remove employee role!
		if not daffy.db.get_value("Employee", {"user_id": user}):
			try:
				user = daffy.get_doc("User", user)
				for role in user.get("roles", {"role": "Employee"}):
					user.get("roles").remove(role)
				user.save()
			except daffy.DoesNotExistError:
				pass
