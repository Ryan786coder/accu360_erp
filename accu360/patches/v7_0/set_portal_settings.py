# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals

import daffy

def execute():
	daffy.reload_doctype('Role')
	for dt in ("assessment", "course", "fees"):
		# 'Schools' module changed to the 'Education'
		# daffy.reload_doc("schools", "doctype", dt)
		daffy.reload_doc("education", "doctype", dt)

	for dt in ("domain", "has_domain", "domain_settings"):
		daffy.reload_doc("core", "doctype", dt)

	daffy.reload_doc('website', 'doctype', 'portal_menu_item')

	daffy.get_doc('Portal Settings').sync_menu()

	if 'schools' in daffy.get_installed_apps():
		domain = daffy.get_doc('Domain', 'Education')
		domain.setup_domain()
	else:
		domain = daffy.get_doc('Domain', 'Manufacturing')
		domain.setup_data()
		domain.setup_sidebar_items()
