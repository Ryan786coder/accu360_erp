# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# MIT License. See license.txt

from __future__ import unicode_literals

import daffy
from collections import Counter
from daffy.core.doctype.user.user import STANDARD_USERS

def execute():
	daffy.reload_doc("core", "doctype", "system_settings")
	system_settings = daffy.get_doc("System Settings")

	# set values from global_defauls
	global_defaults = daffy.db.get_value("Global Defaults", None,
		["time_zone", "date_format", "number_format", "float_precision", "session_expiry"], as_dict=True)

	if global_defaults:
		for key, val in global_defaults.items():
			if not system_settings.get(key):
				system_settings.set(key, val)

	# language
	if not system_settings.get("language"):
		# find most common language
		lang = daffy.db.sql_list("""select language from `tabUser`
			where ifnull(language, '')!='' and language not like "Loading%%" and name not in ({standard_users})""".format(
			standard_users=", ".join(["%s"]*len(STANDARD_USERS))), tuple(STANDARD_USERS))
		lang = Counter(lang).most_common(1)
		lang = (len(lang) > 0) and lang[0][0] or "english"

		system_settings.language = lang

	system_settings.flags.ignore_mandatory = True
	system_settings.save()

	global_defaults = daffy.get_doc("Global Defaults")
	global_defaults.flags.ignore_mandatory = True
	global_defaults.save()
