from __future__ import unicode_literals
import daffy
from daffy.utils import cint

def execute():
	daffy.reload_doc("accu360_integrations", "doctype","woocommerce_settings")
	doc = daffy.get_doc("Woocommerce Settings")

	if cint(doc.enable_sync):
		doc.creation_user = doc.modified_by
		doc.save(ignore_permissions=True)