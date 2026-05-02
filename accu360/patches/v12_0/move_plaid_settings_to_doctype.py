# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy


def execute():
	daffy.reload_doc("accu360_integrations", "doctype", "plaid_settings")
	plaid_settings = daffy.get_single("Plaid Settings")
	if plaid_settings.enabled:
		if not (daffy.conf.plaid_client_id and daffy.conf.plaid_env and daffy.conf.plaid_secret):
			plaid_settings.enabled = 0
		else:
			plaid_settings.update({
				"plaid_client_id": daffy.conf.plaid_client_id,
				"plaid_env": daffy.conf.plaid_env,
				"plaid_secret": daffy.conf.plaid_secret
			})
		plaid_settings.flags.ignore_mandatory = True
		plaid_settings.save()
