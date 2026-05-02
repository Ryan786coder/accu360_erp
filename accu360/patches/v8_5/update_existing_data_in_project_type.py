# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("projects", "doctype", "project_type")
	daffy.reload_doc("projects", "doctype", "project")

	project_types = ["Internal", "External", "Other"]

	for project_type in project_types:
		if not daffy.db.exists("Project Type", project_type):
			p_type = daffy.get_doc({
				"doctype": "Project Type",
				"project_type": project_type
			})
			p_type.insert()