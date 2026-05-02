from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('accu360_integrations', 'doctype', 'shopify_settings')
	daffy.db.set_value('Shopify Settings', None, 'app_type', 'Private')