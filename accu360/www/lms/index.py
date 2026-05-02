from __future__ import unicode_literals
import accu360.education.utils as utils
import daffy

no_cache = 1

def get_context(context):
	context.education_settings = daffy.get_single("Education Settings")
	if not context.education_settings.enable_lms:
		daffy.local.flags.redirect_location = '/'
		raise daffy.Redirect
	context.featured_programs = get_featured_programs()


def get_featured_programs():
	return utils.get_portal_programs()