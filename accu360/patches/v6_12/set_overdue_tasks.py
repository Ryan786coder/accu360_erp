from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Task")

	from accu360.projects.doctype.task.task import set_tasks_as_overdue
	set_tasks_as_overdue()
