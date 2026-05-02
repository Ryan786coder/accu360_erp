from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('Task')
	for t in daffy.get_all('Task', fields=['name']):
		task = daffy.get_doc('Task', t.name)
		task.update_depends_on()
		if task.depends_on_tasks:
			task.db_set('depends_on_tasks', task.depends_on_tasks, update_modified=False)
