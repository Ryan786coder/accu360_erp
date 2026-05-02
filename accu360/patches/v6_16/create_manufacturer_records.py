# Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cstr

def execute():
	daffy.reload_doc("stock", "doctype", "manufacturer")
	daffy.reload_doctype("Item")
	
	for d in daffy.db.sql("""select distinct manufacturer from tabItem 
		where ifnull(manufacturer, '') != '' and disabled=0"""):
			manufacturer_name = cstr(d[0]).strip()
			if manufacturer_name and not daffy.db.exists("Manufacturer", manufacturer_name):
				man = daffy.new_doc("Manufacturer")
				man.short_name = manufacturer_name
				man.full_name = manufacturer_name
				man.save()
