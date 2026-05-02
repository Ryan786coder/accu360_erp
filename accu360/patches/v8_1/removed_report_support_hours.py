# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.db.sql(""" update `tabAuto Email Report` set report = %s
		where name = %s""", ('Support Hour Distribution', 'Support Hours'))

	daffy.db.sql(""" update `tabCustom Role` set report = %s
		where report = %s""", ('Support Hour Distribution', 'Support Hours'))

	daffy.delete_doc('Report', 'Support Hours')