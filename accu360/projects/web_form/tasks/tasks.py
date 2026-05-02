from __future__ import unicode_literals

import daffy

def get_context(context):
	if daffy.form_dict.project:
		context.parents = [{'title': daffy.form_dict.project, 'route': '/projects?project='+ daffy.form_dict.project}]
		context.success_url = "/projects?project=" + daffy.form_dict.project
		
	elif context.doc and context.doc.get('project'):
		context.parents = [{'title': context.doc.project, 'route': '/projects?project='+ context.doc.project}]
		context.success_url = "/projects?project=" + context.doc.project
