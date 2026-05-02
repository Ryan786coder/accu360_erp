# -*- coding: utf-8 -*-
from __future__ import unicode_literals
import daffy

def execute():
	# convert milestones to tasks
	daffy.reload_doctype("Project")
	daffy.reload_doc("projects", "doctype", "project_task")
	daffy.reload_doctype("Task")
	daffy.reload_doc("projects", "doctype", "task_depends_on")
	daffy.reload_doc("projects", "doctype", "time_log")

	for m in daffy.get_all("Project Milestone", "*"):
		if (m.milestone and m.milestone_date
			and daffy.db.exists("Project", m.parent)):
			subject = (m.milestone[:139] + "…") if (len(m.milestone) > 140) else m.milestone
			description = m.milestone
			task = daffy.get_doc({
				"doctype": "Task",
				"subject": subject,
				"description": description if description!=subject else None,
				"expected_start_date": m.milestone_date,
				"status": "Open" if m.status=="Pending" else "Closed",
				"project": m.parent,
			})
			task.flags.ignore_mandatory = True
			task.insert(ignore_permissions=True)

	# remove project milestone
	daffy.delete_doc("DocType", "Project Milestone")

	# remove calendar events for milestone
	for e in daffy.get_all("Event", ["name"], {"ref_type": "Project"}):
		daffy.delete_doc("Event", e.name)
