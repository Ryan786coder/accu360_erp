# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import daffy.permissions

def execute():
	daffy.reload_doc("core", "doctype", "block_module")
	daffy.reload_doctype("User")
	daffy.reload_doctype("Lead")
	daffy.reload_doctype("Contact")

	daffy.reload_doc('email', 'doctype', 'email_group')
	daffy.reload_doc('email', 'doctype', 'email_group_member')
	daffy.reload_doc('email', 'doctype', 'newsletter')

	daffy.permissions.reset_perms("Newsletter")

	if not daffy.db.exists("Role", "Newsletter Manager"):
		daffy.get_doc({"doctype": "Role", "role": "Newsletter Manager"}).insert()

	for userrole in daffy.get_all("Has Role", "parent", {"role": "Sales Manager", "parenttype": "User"}):
		if daffy.db.exists("User", userrole.parent):
			user = daffy.get_doc("User", userrole.parent)
			user.append("roles", {
				"doctype": "Has Role",
				"role": "Newsletter Manager"
			})
			user.flags.ignore_mandatory = True
			user.save()

	# create default lists
	general = daffy.new_doc("Email Group")
	general.title = "General"
	general.insert()
	general.import_from("Lead")
	general.import_from("Contact")
