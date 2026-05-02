from __future__ import unicode_literals
import daffy
import accu360.setup.install

def execute():
	daffy.reload_doc("website", "doctype", "web_form_field", force=True, reset_permissions=True)
	#accu360.setup.install.add_web_forms()
