from __future__ import unicode_literals
import daffy, os
from daffy.installer import remove_from_installed_apps

def execute():
	reload_doctypes_for_schools_icons()

	daffy.reload_doc('website', 'doctype', 'portal_settings')
	daffy.reload_doc('website', 'doctype', 'portal_menu_item')
	daffy.reload_doc('buying', 'doctype', 'request_for_quotation')

	if 'schools' in daffy.get_installed_apps():
		if not daffy.db.exists('Module Def', 'Schools') and daffy.db.exists('Module Def', 'Academics'):

			# 'Schools' module changed to the 'Education'
			# daffy.rename_doc("Module Def", "Academics", "Schools")

			daffy.rename_doc("Module Def", "Academics", "Education")

		remove_from_installed_apps("schools")

def reload_doctypes_for_schools_icons():
	# 'Schools' module changed to the 'Education'
	# base_path = daffy.get_app_path('accu360', 'schools', 'doctype')

	base_path = daffy.get_app_path('accu360', 'education', 'doctype')
	for doctype in os.listdir(base_path):
		if os.path.exists(os.path.join(base_path, doctype, doctype + '.json')) \
			and doctype not in ("fee_component", "assessment", "assessment_result"):
			daffy.reload_doc('education', 'doctype', doctype)