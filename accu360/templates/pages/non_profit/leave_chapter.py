from __future__ import unicode_literals
import daffy

def get_context(context):
	context.no_cache = True
	chapter = daffy.get_doc('Chapter', daffy.form_dict.name)
	context.member_deleted = True
	context.chapter = chapter
