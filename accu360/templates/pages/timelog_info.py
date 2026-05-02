from __future__ import unicode_literals
import daffy

from daffy import _

def get_context(context):
	context.no_cache = 1

	timelog = daffy.get_doc('Time Log', daffy.form_dict.timelog)
	
	context.doc = timelog