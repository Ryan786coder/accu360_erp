from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("System Settings")
	ss = daffy.get_doc("System Settings", "System Settings")
	ss.email_footer_address = daffy.db.get_default("company")
	ss.flags.ignore_mandatory = True
	ss.save()
