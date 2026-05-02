# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	""" 
		disable the instructor role for companies with domain other than
		Education.
	"""

	domains = daffy.db.sql_list("select domain from tabCompany")
	if "Education" not in domains:
		if daffy.db.exists("Role", "Instructor"):
			role = daffy.get_doc("Role", "Instructor")
			role.disabled = 1
			role.save(ignore_permissions=True)