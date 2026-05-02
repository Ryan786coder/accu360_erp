from __future__ import unicode_literals
import daffy

def execute():
	# 'Schools' module changed to the 'Education'
	# daffy.reload_doc('schools', 'doctype', 'student_group_student')

	daffy.reload_doc('education', 'doctype', 'student_group_student')
	daffy.db.sql("update `tabStudent Group Student` set active=1")
