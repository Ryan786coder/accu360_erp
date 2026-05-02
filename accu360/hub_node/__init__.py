# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

@daffy.whitelist()
def enable_hub():
	hub_settings = daffy.get_doc('Marketplace Settings')
	hub_settings.register()
	daffy.db.commit()
	return hub_settings

@daffy.whitelist()
def sync():
	hub_settings = daffy.get_doc('Marketplace Settings')
	hub_settings.sync()
