from __future__ import unicode_literals

data = {
	'desktop_icons': [
		'Student',
		'Program',
		'Course',
		'Student Group',
		'Instructor',
		'Fees',
		'Task',
		'ToDo',
		'Education',
		'Student Attendance Tool',
		'Student Applicant'
	],
	'default_portal_role': 'Student',
	'restricted_roles': [
		'Student',
		'Instructor',
		'Academics User',
		'Education Manager'
	],
	'modules': [
		'Education'
	],
	'custom_fields': {
		'Sales Invoice': [
			{
				'fieldname': 'student', 'label': 'Student', 'fieldtype': 'Link', 'options': 'Student',
				'insert_after': 'naming_series'
			},
			{
				'fieldname': 'student_name', 'label': 'Student Name', 'fieldtype': 'Data', 'fetch_from': 'student.title',
				'insert_after': 'student', 'read_only': True
			},
			{
				'fieldname': 'program', 'label': 'Program', 'fieldtype': 'Link', 'options': 'Program',
				'insert_after': 'student_name', 'read_only': True
			},
			{
				'fieldname': 'course', 'label': 'Course', 'fieldtype': 'Link', 'options': 'Course',
				'insert_after': 'program', 'read_only': True
			},
			{
				'fieldname': 'academic_year', 'label': 'Academic Year', 'fieldtype': 'Link', 'options': 'Academic Year',
				'insert_after': 'course', 'read_only': True
			}
		]
	},
	'on_setup': 'accu360.education.setup.setup_education'

}