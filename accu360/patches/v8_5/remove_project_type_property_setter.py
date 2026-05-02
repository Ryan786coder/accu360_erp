from __future__ import unicode_literals
import daffy

def execute():
	ps = daffy.db.get_value('Property Setter', dict(doc_type='Project', field_name='project_type',
		property='options'))
	if ps:
		daffy.delete_doc('Property Setter', ps)

	project_types = daffy.db.sql_list('select distinct project_type from tabProject')

	for project_type in project_types:
		if project_type and not daffy.db.exists("Project Type", project_type):
			p_type = daffy.get_doc({
				"doctype": "Project Type",
				"project_type": project_type
			})
			p_type.insert()