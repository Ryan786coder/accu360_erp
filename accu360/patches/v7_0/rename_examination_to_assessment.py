# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

from daffy.model.utils.rename_field import rename_field

def execute():
	if daffy.db.exists("DocType", "Examination"):
		daffy.rename_doc("DocType", "Examination", "Assessment")
		daffy.rename_doc("DocType", "Examination Result", "Assessment Result")

		# 'Schools' module changed to the 'Education'
		# daffy.reload_doc("schools", "doctype", "assessment")
		# daffy.reload_doc("schools", "doctype", "assessment_result")

		daffy.reload_doc("education", "doctype", "assessment")
		daffy.reload_doc("education", "doctype", "assessment_result")

		rename_field("Assessment", "exam_name", "assessment_name")
		rename_field("Assessment", "exam_code", "assessment_code")
	
		daffy.db.sql("delete from `tabPortal Menu Item` where route = '/examination'")