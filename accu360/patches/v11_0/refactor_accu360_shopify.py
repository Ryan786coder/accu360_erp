from __future__ import unicode_literals
import daffy
from daffy.installer import remove_from_installed_apps

def execute():
	daffy.reload_doc('accu360_integrations', 'doctype', 'shopify_settings')
	daffy.reload_doc('accu360_integrations', 'doctype', 'shopify_tax_account')
	daffy.reload_doc('accu360_integrations', 'doctype', 'shopify_log')
	daffy.reload_doc('accu360_integrations', 'doctype', 'shopify_webhook_detail')

	if 'accu360_shopify' in daffy.get_installed_apps():
		remove_from_installed_apps('accu360_shopify')

		daffy.delete_doc("Module Def", 'accu360_shopify')

		daffy.db.commit()

		daffy.db.sql("truncate `tabShopify Log`")

		setup_app_type()
	else:
		disable_shopify()

def setup_app_type():
	try:
		shopify_settings = daffy.get_doc("Shopify Settings")
		shopify_settings.app_type = 'Private'
		shopify_settings.update_price_in_accu360_price_list = 0 if getattr(shopify_settings, 'push_prices_to_shopify', None) else 1
		shopify_settings.flags.ignore_mandatory = True
		shopify_settings.ignore_permissions = True
		shopify_settings.save()
	except Exception:
		daffy.db.set_value("Shopify Settings", None, "enable_shopify", 0)
		daffy.log_error(daffy.get_traceback())

def disable_shopify():
	# due to daffy.db.set_value wrongly written and enable_shopify being default 1
	# Shopify Settings isn't properly configured and leads to error
	shopify = daffy.get_doc('Shopify Settings')

	if shopify.app_type == "Public" or shopify.app_type == None or \
		(shopify.enable_shopify and not (shopify.shopify_url or shopify.api_key)):
		daffy.db.set_value("Shopify Settings", None, "enable_shopify", 0)
