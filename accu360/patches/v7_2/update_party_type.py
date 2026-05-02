# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('setup', 'doctype', 'party_type')
	make_party_type()

def make_party_type():
	for party_type in ["Customer", "Supplier", "Employee"]:
		if not daffy.db.get_value("Party Type", party_type):
			doc = daffy.new_doc("Party Type")
			doc.party_type = party_type
			doc.save(ignore_permissions=True)