from __future__ import unicode_literals
import daffy

def execute():
	name = daffy.db.sql(""" select name from `tabPatch Log` \
		where \
			patch like 'execute:daffy.db.sql("update `tabProduction Order` pro set description%' """)
	if not name:
		daffy.db.sql("update `tabProduction Order` pro \
			set \
				description = (select description from tabItem where name=pro.production_item) \
			where \
				ifnull(description, '') = ''")
