# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('crm', 'doctype', 'opportunity')
	daffy.reload_doc('crm', 'doctype', 'opportunity_item')

	# all existing opportunities were with items
	daffy.db.sql("update `tabDocType` set module = 'CRM' where name='Opportunity Item'")
	daffy.db.sql("update tabOpportunity set with_items=1, title=customer_name")
	daffy.db.sql("update `tabEmail Account` set append_to='Opportunity' where append_to='Lead'")
