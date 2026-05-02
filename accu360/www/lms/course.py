from __future__ import unicode_literals
import accu360.education.utils as utils
import daffy

no_cache = 1

def get_context(context):
	try:
		program = daffy.form_dict['program']
		course_name = daffy.form_dict['name']
	except KeyError:
		daffy.local.flags.redirect_location = '/lms'
		raise daffy.Redirect

	context.education_settings = daffy.get_single("Education Settings")
	course = daffy.get_doc('Course', course_name)
	context.program = program
	context.course = course

	context.topics = course.get_topics()
	context.has_access =  utils.allowed_program_access(context.program)
	context.progress = get_topic_progress(context.topics, course, context.program)

def get_topic_progress(topics, course, program):
	progress = {topic.name: utils.get_topic_progress(topic, course.name, program) for topic in topics}
	return progress
