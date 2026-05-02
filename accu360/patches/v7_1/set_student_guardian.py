from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists("DocType", "Guardian"):

		# 'Schools' module changed to the 'Education'
		# daffy.reload_doc("schools", "doctype", "student")
		# daffy.reload_doc("schools", "doctype", "student_guardian")
		# daffy.reload_doc("schools", "doctype", "student_sibling")

		daffy.reload_doc("education", "doctype", "student")
		daffy.reload_doc("education", "doctype", "student_guardian")
		daffy.reload_doc("education", "doctype", "student_sibling")
		if "student" not in daffy.db.get_table_columns("Guardian"):
			return
		guardian = daffy.get_all("Guardian", fields=["name", "student"])
		for d in guardian:
			if d.student:
				student = daffy.get_doc("Student", d.student)
				if student:
					student.append("guardians", {"guardian": d.name})
					student.save()
