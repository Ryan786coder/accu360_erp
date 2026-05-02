from __future__ import unicode_literals
import daffy

def execute():
	for project in daffy.db.sql_list("select name from tabProject"):
		daffy.reload_doc("projects", "doctype", "project")
		p = daffy.get_doc("Project", project)
		p.update_milestones_completed()
		p.db_set("percent_milestones_completed", p.percent_milestones_completed)
