# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists('Module Def', 'Subscription'):
		daffy.db.sql(""" delete from `tabModule Def` where name = 'Subscription'""")