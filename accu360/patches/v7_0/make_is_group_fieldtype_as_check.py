from __future__ import unicode_literals
import daffy

def execute():
	for doctype in ["Sales Person", "Customer Group", "Item Group", "Territory"]:
		
		# convert to 1 or 0
		daffy.db.sql("update `tab{doctype}` set is_group = if(is_group='Yes',1,0) "
			.format(doctype=doctype))

		daffy.db.commit()

		# alter fields to int
				
		daffy.db.sql("alter table `tab{doctype}` change is_group is_group int(1) default '0'"
			.format(doctype=doctype))

		daffy.reload_doctype(doctype)
