# -*- coding: utf-8 -*-
# Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy, accu360
import daffy.defaults
from daffy.model.document import Document
from daffy.utils import cint, flt, getdate, add_days, cstr, nowdate, formatdate
import json

class GatePass(Document):

	def validate(self):
		self.validate_serial_no()

	def get_customer_contact(self):
		from accu360.accounts.party import get_party_details
		party = get_party_details(self.customer)
		if party.contact_mobile:
			self.contact_number = party.contact_mobile



	def get_item_details(self, args=None, for_update=False):
		item = daffy.db.sql("""select i.name, i.stock_uom, i.item_name, i.item_code,
				i.has_batch_no, i.sample_quantity, i.has_serial_no,
				id.expense_account, id.buying_cost_center
			from `tabItem` i LEFT JOIN `tabItem Default` id ON i.name=id.parent and id.company=%s
			where i.name=%s
				and i.disabled=0
				and (i.end_of_life is null or i.end_of_life='0000-00-00' or i.end_of_life > %s)""",
			(self.company, args.get('item_code'), nowdate()), as_dict = 1)

		if not item:
			daffy.throw(_("Item {0} is not active or end of life has been reached").format(args.get("item_code")))

		item = item[0]


		ret = daffy._dict({
			'item_name' : item.item_name,
			'batch_no': '',
			'serial_no': '',
			'has_serial_no'	: item.has_serial_no,
			'has_batch_no': item.has_batch_no
		})

		return ret



	def validate_serial_no(self):
		for item in self.item_details_2:
			if not item.serial_no:
				continue

			for serial_no in item.serial_no.split("\n"):
				if serial_no:
					serial_no_details = daffy.db.get_value("Serial No", serial_no,
						["item_code","name"], as_dict=1)
					

					if not serial_no_details:
						daffy.throw("Serial Number: {0} not in stock".format(serial_no))



	


@daffy.whitelist()
def check_pending_docs_(item_code, has_serial):
	data = daffy.db.sql("""
		SELECT
		gpi.item_code,
		gpi.serial_no,
		gpi.has_serial
		FROM `tabGate Pass` gp
		JOIN `tabGate Pass Item 2` gpi
		ON gp.name = gpi.parent
		WHERE gp.gate_status="Pending" and gp.category="Item/Asset Movement" or gp.gate_status="In Process" and gp.category="Item/Asset Movement"
		""", as_dict=1)

	for item in data:
		
		if item.item_code == item_code and item.has_serial == int(has_serial):
	
			#daffy.throw("Item {0} already exists !".format(item_code))
			return item


@daffy.whitelist()
def check_pending_docs_scan(items):
	data = daffy.db.sql("""
		SELECT
		gpi.item_code,
		gpi.serial_no,
		gpi.has_serial
		FROM `tabGate Pass` gp
		JOIN `tabGate Pass Item 2` gpi
		ON gp.name = gpi.parent
		WHERE gp.gate_status="Pending" and gp.category="Item/Asset Movement" or gp.gate_status="In Process" and gp.category="Item/Asset Movement"
		""", as_dict=1)

	items = json.loads(items)

	for db_item in data:
		for ui_item in items:
			if db_item.item_code == ui_item.get('item_code') and int(db_item.has_serial) == int(ui_item.get('has_serial')):
				return {
				"item_code": ui_item.get('item_code'),
				"message": "Error"
				}

@daffy.whitelist()
def check_pending_docs_serialized(items):
	data = daffy.db.sql("""
		SELECT
		gpi.item_code,
		gpi.serial_no,
		gpi.has_serial
		FROM `tabGate Pass` gp
		JOIN `tabGate Pass Item 2` gpi
		ON gp.name = gpi.parent
		WHERE gp.gate_status="Pending" and gp.category="Item/Asset Movement" or gp.gate_status="In Process" and gp.category="Item/Asset Movement"
		""", as_dict=1)

	
	
	items = json.loads(items)

	for db_item in data:
		for ui_item in items:
			if db_item.item_code == ui_item.get('item_code') and int(db_item.has_serial) == int(ui_item.get('has_serial')):
				for db_sl_no in db_item.serial_no.split("\n"):
					for ui_sl_no in ui_item.get('serial_no').split("\n"):
						if len(str(db_sl_no).strip(" ")) <= 0:
							pass
						elif str(db_sl_no) == str(ui_sl_no):
							return {
									"item_code": ui_item.get('item_code'),
									"serial_no": ui_sl_no,
									"message": "Error"
									}



	return {"message": "No Error"}