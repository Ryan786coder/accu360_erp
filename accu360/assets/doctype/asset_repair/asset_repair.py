# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import time_diff_in_hours
from daffy.model.document import Document

class AssetRepair(Document):
	def validate(self):
		if self.repair_status == "Completed" and not self.completion_date:
			daffy.throw(_("Please select Completion Date for Completed Repair"))
		self.validate_source_change()

	def on_submit(self):
		if self.repair_status != "Completed":
			daffy.throw(_("Status must be completed"))
		# Check whether all link docs were submitted
		self.validate_stock_entry_submitted()

	def validate_source_change(self):
		# validate source change - External
		ext_refs = daffy.db.sql("""select docstatus from `tabPurchase Order` where asset_repair_ref = %s
			""", (self.name), as_dict=1)
		if len(ext_refs) > 0 and self.source == "Internal":
			daffy.throw("Can't change source type !")

		# validate source change - Internal
		ext_refs = daffy.db.sql("""select docstatus from `tabMaterial Request` where asset_repair_ref = %s
			""", (self.name), as_dict=1)
		if len(ext_refs) > 0 and self.source == "External":
			daffy.throw("Can't change source type !")

	def validate_stock_entry_submitted(self):
		if self.source == "Internal":
			refs = daffy.db.sql("""select name, status from `tabMaterial Request` where asset_repair_ref = %s
				""", (self.name), as_dict=1)
			for i in refs:
				if i.status != "Issued":
					daffy.throw("Material Request <b>{}</b> yet to be Issued !".format(i.name))


		elif self.source == "External":
			refs = daffy.db.sql("""select name, status from `tabPurchase Order` where asset_repair_ref = %s
				""", (self.name), as_dict=1)

			for i in refs:
				if i.status == 'Draft':
					daffy.throw("Order <b>{}</b> is in Draft status!".format(i.name))
				elif not i.status == 'Completed' and not i.status == 'To Receive' and not i.status=="To Bill":
					daffy.throw("Order <b>{}</b> not yet Completed!".format(i.name))

	def create_material_request(self):
		if len(daffy.db.get_list('Material Request',
			filters={'asset_repair_ref': self.name},fields=['name'])) >= 1:
			daffy.throw("""Multiple Material Requests are not allowed\n
				against one Asset Repair document.\n
				Alternatively you can create multiple Asset Repair\n
				documents or update existing Material Request Items""")

		if not self.warehouse:
			daffy.throw("Warehouse is required !")

		if not len(self.log_items) > 0:
			daffy.throw("At least one item is required !")

		items = []
		for item in self.log_items:
			items.append({
				"warehouse": self.warehouse,
				"item_code": item.item_code,
				"item_name": item.item_name,
				"description": item.description,
				"qty": item.qty,
				"uom": item.uom,
				"stock_uom": item.uom,
				"conversion_factor": item.conversion_factor,
				"schedule_date": daffy.utils.nowdate()
			})

		mr = daffy.new_doc("Material Request")
		mr.material_request_type = "Material Issue"
		mr.from_warehouse = self.warehouse
		mr.asset_repair_ref = self.name
		mr.set("items", items)
		mr.flags.ignore_mandatory = True
		mr.flags.ignore_validate = True
		mr.insert()
		daffy.msgprint("Material Request created")



	def create_purchase_order(self):
		if len(daffy.db.get_list('Purchase Order',
			filters={'asset_repair_ref': self.name},fields=['name'])) >= 1:
			daffy.throw("""Multiple Purchase Orders are not allowed\n
				against one Asset Repair document.\n
				Alternatively you can create multiple Asset Repair\n
				documents or update existing Purchase Order Items""")

		po = daffy.new_doc("Purchase Order")
		po.flags.ignore_mandatory = True
		po.flags.ignore_validate = True
		po.flags.ignore_permissions = True
		po.asset_repair_ref = self.name
		po.save()

		return po.name

	def get_sub_item(self, doc):
		doc_a = daffy.get_doc("Sub Item",doc)
		list1 = []
		for t in doc_a.get("sub_item_details"):
			list1.append({
				'item_name':t.item_name,
				'item_description':t.item_description,
				'position':t.position
				})

		return list1

	def get_sub_item_check_up(self, doc):
		doc_b = daffy.get_doc("Assets Check Up For Maintenance",doc)
		list2 = []
		for t in doc_b.get("sub_item_for_maintenance"):
			list2.append({
				'sub_item':t.sub_item,
				'item_description':t.item_description,
				'position':t.position,
				'repair_description':t.repair_description
				})

		return list2


@daffy.whitelist()
def get_downtime(failure_date, completion_date):
	downtime = time_diff_in_hours(completion_date, failure_date)
	return round(downtime, 2)

@daffy.whitelist()
def create_gate_pass(asset_repair_ref):
	gt_pass = daffy.new_doc("Gate Pass")
	gt_pass.update({
		"asset_repair_ref": asset_repair_ref
	})
	return gt_pass
	
