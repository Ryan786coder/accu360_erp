# -*- coding: utf-8 -*-
# Copyright (c) 2015, ESS and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy, json
from daffy.model.document import Document
from daffy.model.rename_doc import rename_doc
from daffy import _

class LabTestTemplate(Document):
	def after_insert(self):
		if not self.item:
			create_item_from_template(self)

	def validate(self):
		self.enable_disable_item()

	def on_update(self):
		# if change_in_item update Item and Price List
		if self.change_in_item and self.is_billable and self.item:
			self.update_item()
			item_price = self.item_price_exists()
			if not item_price:
				if self.lab_test_rate != 0.0:
					price_list_name = daffy.db.get_value("Price List", {"selling": 1})
					if self.lab_test_rate:
						make_item_price(self.lab_test_code, price_list_name, self.lab_test_rate)
					else:
						make_item_price(self.lab_test_code, price_list_name, 0.0)
			else:
				daffy.db.set_value("Item Price", item_price, "price_list_rate", self.lab_test_rate)

			daffy.db.set_value(self.doctype, self.name, "change_in_item", 0)

		elif not self.is_billable and self.item:
			daffy.db.set_value("Item", self.item, "disabled", 1)

		self.reload()

	def on_trash(self):
		# remove template reference from item and disable item
		if self.item:
			try:
				daffy.delete_doc("Item", self.item)
			except Exception:
				daffy.throw(_("Not permitted. Please disable the Lab Test Template"))

	def enable_disable_item(self):
		if self.is_billable:
			if self.disabled:
				daffy.db.set_value('Item', self.item, 'disabled', 1)
			else:
				daffy.db.set_value('Item', self.item, 'disabled', 0)

	def update_item(self):
		item = daffy.get_doc("Item", self.item)
		if item:
			item.update({
				"item_name": self.lab_test_name,
				"item_group": self.lab_test_group,
				"disabled": 0,
				"standard_rate": self.lab_test_rate,
				"description": self.lab_test_description
			})
			item.save()

	def item_price_exists(self):
		item_price = daffy.db.exists({"doctype": "Item Price", "item_code": self.lab_test_code})
		if item_price:
			return item_price[0][0]
		else:
			return False


def create_item_from_template(doc):
	if doc.is_billable:
		disabled = 0
	else:
		disabled = 1
	# insert item
	item =  daffy.get_doc({
	"doctype": "Item",
	"item_code": doc.lab_test_code,
	"item_name":doc.lab_test_name,
	"item_group": doc.lab_test_group,
	"description":doc.lab_test_description,
	"is_sales_item": 1,
	"is_service_item": 1,
	"is_purchase_item": 0,
	"is_stock_item": 0,
	"show_in_website": 0,
	"is_pro_applicable": 0,
	"disabled": disabled,
	"stock_uom": "Unit"
	}).insert(ignore_permissions=True)

	# insert item price
	# get item price list to insert item price
	if doc.lab_test_rate != 0.0:
		price_list_name = daffy.db.get_value("Price List", {"selling": 1})
		if doc.lab_test_rate:
			make_item_price(item.name, price_list_name, doc.lab_test_rate)
		else:
			make_item_price(item.name, price_list_name, 0.0)

	# Set item in the template
	daffy.db.set_value("Lab Test Template", doc.name, "item", item.name)

	doc.reload()

def make_item_price(item, price_list_name, item_price):
	daffy.get_doc({
		"doctype": "Item Price",
		"price_list": price_list_name,
		"item_code": item,
		"price_list_rate": item_price
	}).insert(ignore_permissions=True)

@daffy.whitelist()
def change_test_code_from_template(lab_test_code, doc):
	doc = daffy._dict(json.loads(doc))

	if daffy.db.exists({ "doctype": "Item", "item_code": lab_test_code}):
		daffy.throw(_("Lab Test Item {0} already exist").format(lab_test_code))
	else:
		rename_doc("Item", doc.name, lab_test_code, ignore_permissions=True)
		daffy.db.set_value("Lab Test Template", doc.name, "lab_test_code", lab_test_code)
		daffy.db.set_value("Lab Test Template", doc.name, "lab_test_name", lab_test_code)
		rename_doc("Lab Test Template", doc.name, lab_test_code, ignore_permissions=True)
	return lab_test_code
