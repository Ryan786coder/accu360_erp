from __future__ import unicode_literals

import daffy
from daffy import _

no_cache = 1

def get_context(context):
	if daffy.session.user=='Guest':
		daffy.throw(_("You need to be logged in to access this page"), daffy.PermissionError)

	context.show_sidebar=True

	if daffy.db.exists("Patient", {'email': daffy.session.user}):
		patient = daffy.get_doc("Patient", {'email': daffy.session.user})
		context.doc = patient
		daffy.form_dict.new = 0
		daffy.form_dict.name = patient.name

def get_patient():
	return daffy.get_value("Patient",{"email": daffy.session.user}, "name")

def has_website_permission(doc, ptype, user, verbose=False):
	if doc.name == get_patient():
		return True
	else:
		return False
