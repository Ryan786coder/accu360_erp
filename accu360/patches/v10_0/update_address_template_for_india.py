# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from accu360.regional.india.setup import update_address_template

def execute():
	if daffy.db.get_value('Company',  {'country': 'India'},  'name'):
		address_template = daffy.db.get_value('Address Template', 'India', 'template')
		if not address_template or "gstin" not in address_template:
			update_address_template()
