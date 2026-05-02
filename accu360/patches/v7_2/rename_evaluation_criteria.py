from __future__ import unicode_literals
import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	# 'Schools' module changed to the 'Education'


	daffy.rename_doc("DocType", "Evaluation Criteria", "Assessment Criteria", force=True)
	# daffy.reload_doc("schools", "doctype", "assessment_criteria")
	daffy.reload_doc("education", "doctype", "assessment_criteria")
	if 'evaluation_criteria' in daffy.db.get_table_columns('Assessment Criteria'):
		rename_field("Assessment Criteria", "evaluation_criteria", "assessment_criteria")

	daffy.rename_doc("DocType", "Assessment Evaluation Criteria", "Assessment Plan Criteria", force=True)
	# daffy.reload_doc("schools", "doctype", "assessment_plan_criteria")
	daffy.reload_doc("education", "doctype", "assessment_plan_criteria")
	if 'evaluation_criteria' in daffy.db.get_table_columns('Assessment Plan'):
		rename_field("Assessment Plan Criteria", "evaluation_criteria", "assessment_criteria")

	# daffy.reload_doc("schools", "doctype", "assessment_plan")
	daffy.reload_doc("education", "doctype", "assessment_plan")
	rename_field("Assessment Plan", "evaluation_criterias", "assessment_criteria")

	# daffy.reload_doc("schools", "doctype", "assessment_result_detail")
	daffy.reload_doc("education", "doctype", "assessment_result_detail")
	if 'evaluation_criteria' in daffy.db.get_table_columns('Assessment Result Detail'):
		rename_field("Assessment Result Detail", "evaluation_criteria", "assessment_criteria")

	daffy.rename_doc("DocType", "Course Evaluation Criteria", "Course Assessment Criteria", force=True)
	# daffy.reload_doc("schools", "doctype", "course_assessment_criteria")
	daffy.reload_doc("education", "doctype", "course_assessment_criteria")
	if 'evaluation_criteria' in daffy.db.get_table_columns('Course Assessment Criteria'):
		rename_field("Course Assessment Criteria", "evaluation_criteria", "assessment_criteria")

	# daffy.reload_doc("schools", "doctype", "course")
	daffy.reload_doc("education", "doctype", "course")
	if 'evaluation_criteria' in daffy.db.get_table_columns('Course'):
		rename_field("Course", "evaluation_criterias", "assessment_criteria")
