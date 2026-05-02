# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists('Module Def', 'Fleet Management'):
		daffy.db.sql("""delete from `tabModule Def`
			where module_name = 'Fleet Management'""")