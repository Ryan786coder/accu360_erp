# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy import _
from daffy.utils import nowdate, getdate, today
from accu360.assets.doctype.asset_maintenance.asset_maintenance import calculate_next_due_date_

class AssetMaintenanceLog(Document):

	def before_insert(self):
		if self.asset_name and daffy.db.get_value("Asset",  self.asset_name, "serial_no"):
			self.serial_no = daffy.db.get_value("Asset",  self.asset_name, "serial_no")
		
	def validate(self):
		if not self.due_date:
			self.due_date = today()

		if getdate(self.due_date) < getdate(nowdate()) and self.maintenance_status not in ["Completed", "Cancelled"]:
			self.maintenance_status = "Overdue"

		if self.maintenance_status == "Completed" and not self.completion_date:
			daffy.throw(_("Please select Completion Date for Completed Asset Maintenance Log"))

		if self.maintenance_status != "Completed" and self.completion_date:
			daffy.throw(_("Please select Maintenance Status as Completed or remove Completion Date"))

		self.validate_source_change()

	def on_submit(self):
		# Check whether all link docs were submitted
		self.validate_stock_entry_submitted()

		if self.maintenance_status not in ['Completed', 'Cancelled']:
			daffy.throw(_("Maintenance Status has to be Cancelled or Completed to Submit"))
		self.update_maintenance_task()

	def update_maintenance_task(self):
		if self.periodicity == "On Meter Reading":
			return
			
		asset_maintenance_doc = daffy.get_doc('Asset Maintenance Task', self.task)
		if self.maintenance_status == "Completed":
			if asset_maintenance_doc.last_completion_date != self.completion_date:
				next_due_date = calculate_next_due_date_(periodicity = self.periodicity, multiplied_by = asset_maintenance_doc.multiplied_by_1, 
					last_completion_date = self.completion_date)
				asset_maintenance_doc.last_completion_date = self.completion_date
				asset_maintenance_doc.next_due_date = next_due_date
				asset_maintenance_doc.maintenance_status = "Planned"
				asset_maintenance_doc.save()
		if self.maintenance_status == "Cancelled":
			asset_maintenance_doc.maintenance_status = "Cancelled"
			asset_maintenance_doc.save()
		asset_maintenance_doc = daffy.get_doc('Asset Maintenance', self.asset_maintenance)
		asset_maintenance_doc.save()

	def validate_source_change(self):
		# validate source change 
		ext_refs = daffy.db.sql("""select docstatus from `tabPurchase Order` where asset_maintenance_log_ref = %s
			""", (self.name), as_dict=1)
		if len(ext_refs) > 0 and self.source == "Internal":
			daffy.throw("Can't change source type !")

		# validate source change 
		ext_refs = daffy.db.sql("""select docstatus from `tabMaterial Request` where asset_maintenance_log_ref = %s
			""", (self.name), as_dict=1)
		if len(ext_refs) > 0 and self.source == "External":
			daffy.throw("Can't change source type !")

	def validate_stock_entry_submitted(self):
		if self.source == "Internal":
			refs = daffy.db.sql("""select name, status from `tabMaterial Request` where asset_maintenance_log_ref = %s
				""", (self.name), as_dict=1)
			for i in refs:
				if i.status != "Issued":
					daffy.throw("Material Request <b>{}</b> yet to be Issued !".format(i.name))

			

		elif self.source == "External":
			refs = daffy.db.sql("""select name, status from `tabPurchase Order` where asset_maintenance_log_ref = %s
				""", (self.name), as_dict=1)

			for i in refs:
				if i.status == 'Draft':
					daffy.throw("Order <b>{}</b> is in Draft status!".format(i.name))
				elif not i.status == 'Completed' and not i.status == 'To Receive' and not i.status=="To Bill":
					daffy.throw("Order <b>{}</b> not yet Completed!".format(i.name))

			

	def create_material_request(self):
		if len(daffy.db.get_list('Material Request',
			filters={'asset_maintenance_log_ref': self.name},fields=['name'])) >= 1:
			daffy.throw("""Multiple Material Requests are not allowed\n
				against one Maintenance Log document.\n
				Alternatively you can create multiple Maintenance Log\n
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
		mr.asset_maintenance_log_ref = self.name
		mr.set("items", items)
		mr.flags.ignore_mandatory = True
		mr.flags.ignore_validate = True
		mr.insert()
		daffy.msgprint("Material Request created")
		self.db_set("maintenance_status", "In progress")


	def create_purchase_order(self):
		if len(daffy.db.get_list('Purchase Order',
			filters={'asset_maintenance_log_ref': self.name},fields=['name'])) >= 1:
			daffy.throw("""Multiple Purchase Orders are not allowed\n
				against one Maintenance Log document.\n
				Alternatively you can create multiple Maintenance Log\n
				documents or update existing Purchase Order Items""")

		po = daffy.new_doc("Purchase Order")
		po.flags.ignore_mandatory = True
		po.flags.ignore_validate = True
		po.flags.ignore_permissions = True
		po.asset_maintenance_log_ref = self.name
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

@daffy.whitelist()
@daffy.validate_and_sanitize_search_inputs
def get_maintenance_tasks(doctype, txt, searchfield, start, page_len, filters):
	asset_maintenance_tasks = daffy.db.get_values('Asset Maintenance Task', {'parent':filters.get("asset_maintenance")}, 'maintenance_task')
	return asset_maintenance_tasks

@daffy.whitelist()
def update_maintenance_log_status():
	logs = daffy.db.get_all(doctype="Asset Maintenance Log", filters={"maintenance_status": "Planned"}, fields=["name"])
	for name in logs:
		doc = daffy.get_doc("Asset Maintenance Log", name.name)
		doc.save()
	
@daffy.whitelist()
def create_gate_pass(asset_maintenance_log_ref):
	gt_pass = daffy.new_doc("Gate Pass")
	gt_pass.update({
		"asset_maintenance_log_ref": asset_maintenance_log_ref
	})
	return gt_pass
	
