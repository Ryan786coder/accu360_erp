from __future__ import unicode_literals
import daffy

from daffy import _

def get_context(context):
	context.no_cache = 1

	task = daffy.get_doc('Task', daffy.form_dict.task)
	
	context.comments = daffy.get_all('Communication', filters={'reference_name': task.name, 'comment_type': 'comment'},
	fields=['subject', 'sender_full_name', 'communication_date'])
	
	context.doc = task