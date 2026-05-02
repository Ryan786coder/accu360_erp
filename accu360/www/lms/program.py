from __future__ import unicode_literals
import accu360.education.utils as utils
import daffy
from daffy import _

no_cache = 1

def get_context(context):
	try:
		program = daffy.form_dict['program']
	except KeyError:
		daffy.local.flags.redirect_location = '/lms'
		raise daffy.Redirect

	context.education_settings = daffy.get_single("Education Settings")
	context.program = get_program(program)
	context.courses = [daffy.get_doc("Course", course.course) for course in context.program.courses]
	context.has_access = utils.allowed_program_access(program)
	context.progress = get_course_progress(context.courses, context.program)

def get_program(program_name):
	try:
		return daffy.get_doc('Program', program_name)
	except daffy.DoesNotExistError:
		daffy.throw(_("Program {0} does not exist.".format(program_name)))

def get_course_progress(courses, program):
	progress = {course.name: utils.get_course_progress(course, program) for course in courses}
	return progress