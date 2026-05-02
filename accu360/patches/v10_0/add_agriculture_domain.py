# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	domain = 'Agriculture'
	if not daffy.db.exists('Domain', domain):
		daffy.get_doc({
			'doctype': 'Domain',
			'domain': domain
		}).insert(ignore_permissions=True)