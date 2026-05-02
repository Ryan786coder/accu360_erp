from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy import publish_progress
from accu360.manufacturing.doctype.work_order.work_order import get_default_warehouse


class MultiWorkOrder(Document):

	def get_work_order_refs(self):
		work_order_refs = []
		for i in self.get('required_items'):
			work_order_refs.append(i.work_order_ref)
		return work_order_refs
	

	def on_cancel(self):
		work_order_refs = self.get_work_order_refs()
		docs = {}
		for i in work_order_refs:
			daffy.db.sql("update `tabStock Entry` set docstatus=2 where work_order=%s", (i))
			daffy.db.sql("update `tabJob Card` set docstatus=2 where work_order=%s", (i))
			
			job = daffy.db.sql("select name from `tabJob Card` where work_order=%s",(i), as_dict=1)
			if job:
				for k in job:
					docs[k.name] = 'Job Card'

			stock = daffy.db.sql("select name from `tabStock Entry` where work_order=%s order by creation desc",(i), as_dict=1)

			if stock:
				for k in stock:
					docs[k.name] = 'Stock Entry'

	
		for i in docs:
			daffy.delete_doc(docs[i], i, force=1)

		for i in work_order_refs:
			daffy.db.sql("update `tabWork Order` set docstatus=2 where name=%s", (i))
			daffy.delete_doc("Work Order", i, force=1)



#---------------------------------------------- New Codes -------------------------------------------------------------------------------------
	#----------------------- Global Functions ----------------------------
	def get_item_name(self, item_code):
		item_name = daffy.db.get_value('Item', item_code, 'item_name')
		return item_name

	def get_bom_no(self, item_code):
		bom = daffy.db.sql("select name from `tabBOM` where item=%s and docstatus=1",(item_code), as_dict=1)
		if bom:
			for i in bom:
				bom_no = i.name
		return bom_no
		
	def get_default_warehouse(self):
		warehouse = get_default_warehouse()
		return warehouse.get('wip_warehouse'), warehouse.get('fg_warehouse')

	#---------------------- Validate Functions -------------------------------
	def validate_scrap_warehouse(self, item):
		bom = daffy.db.sql("select s.item_code from `tabBOM` b join `tabBOM Scrap Item` s on b.name=s.parent where b.item=%s", (item), as_dict=1)
		if bom:
			daffy.msgprint("Scrap warehouse is mandatory for Item {0}".format(item))

	def validate_item_name(self, item, idx):
		items = []
		for i in self.get('required_items'):
			items.append(i.production_item)

		if items.count(item) >=2:
			for i in self.get('required_items'):
				if i.production_item == item and i.idx == idx:
					i.production_item = ""
					i.item_name = ""
					i.bom_no = ""
					daffy.msgprint("Item {0} already exists<br/>Increase QTY if required".format(item))
					break

	def validate_skip_backflush(self, i):
		if self.skip_transfer == 1:
			i.skip_transfer = self.skip_transfer
		if self.from_wip_warehouse == 1:
			i.from_wip_warehouse = self.from_wip_warehouse

	def validate(self):
		for i in self.get('required_items'):
			i.planned_start_date = self.production_date
			

	#---------------------------------------------------------------------------------
	#--------------------- Main Function For Item Code Event -------------------------

	def validate_item(self, item_code, idx):
		item_name = self.get_item_name(item_code)
		bom_no = self.get_bom_no(item_code)
		wip_warehouse, fg_warehouse = self.get_default_warehouse()
		
		for i in self.get('required_items'):
			if i.idx == idx:
				i.item_name = item_name
				i.bom_no = bom_no
				i.wip_warehouse = wip_warehouse
				i.fg_warehouse = fg_warehouse
				i.planned_start_date = self.production_date
				self.validate_skip_backflush(i)
		self.validate_scrap_warehouse(item_code)
		self.validate_item_name(item_code, idx)

	#-------------- Fetch Items From Production Plan ----------------------
	def items_from_planning(self, planning):
		data = []
		inserted = []
		p_items = daffy.db.sql("select item_code, bom_no, parent, planned_qty from `tabProduction Plan Item` where parent=%s", (planning), as_dict=True)
		for i in p_items:
			item_name = self.get_item_name(i.item_code)
			wip_warehouse, fg_warehouse = self.get_default_warehouse()
			self.validate_scrap_warehouse(i.item_code)

			if i.item_code not in inserted:
				data.append({"item": i.item_code, "item_name": item_name, "qty": i.planned_qty, "parent": i.parent, "wip_warehouse": wip_warehouse, "fg_warehouse": fg_warehouse, "bom": i.bom_no})
				inserted.append(i.item_code)
			else:
				for idx, j in enumerate(data):
					if i.item_code == j.get('item'):
						qty = j.get('qty') + i.planned_qty
						data[idx] = {"item": i.item_code, "item_name": item_name, "qty": qty, "parent": i.parent, "wip_warehouse": wip_warehouse, "fg_warehouse": fg_warehouse, "bom": i.bom_no}

		self.insert_items(data)



	#------------- Process after Submit ----------------
	def submit_postprocess(self):
		for i in self.get('required_items'):
			work_order_ref = daffy.db.sql("select name, status, total_operating_cost from `tabWork Order` where mwo_ref=%s and production_item=%s",(self.name, i.production_item), as_dict=True)
			if work_order_ref:
				for j in work_order_ref:
					i.work_order_ref = j.name
					i.total_cost = j.total_operating_cost
					i.status = j.status

	#------------- Update Status on refresh Event ----------------
	def update_status_on_refresh(self):
		for i in self.get('required_items'):
			work_order_ref = daffy.db.sql("select name, item_name, production_item, status, total_operating_cost, material_transferred_for_manufacturing, produced_qty, status from `tabWork Order` where mwo_ref=%s and production_item=%s",(self.name, i.production_item), as_dict=True)

			if work_order_ref:
				for j in work_order_ref:
					if i.production_item == j.production_item:
						i.work_order_ref = j.name
						i.total_cost = j.total_operating_cost
						i.status = j.status
					if j.material_transferred_for_manufacturing:
						i.trans_qty = j.material_transferred_for_manufacturing
						daffy.db.sql("update `tabMulti Work Order Item` set trans_qty=%s where parent=%s",(i.trans_qty, self.name))
					else:
						i.trans_qty = j.material_transferred_for_manufacturing
						daffy.db.sql("update `tabMulti Work Order Item` set trans_qty='' where parent=%s",(self.name))

					if j.produced_qty and i.production_item == j.production_item:
						i.produced_qty = j.produced_qty
						daffy.db.sql("update `tabMulti Work Order Item` set produced_qty=%s where parent=%s",(i.produced_qty, self.name))
					else:
						i.produced_qty = j.produced_qty
						daffy.db.sql("update `tabMulti Work Order Item` set produced_qty='' where parent=%s",(self.name))

		if self.production_plan:
			production_plan = daffy.get_doc('Production Plan', self.production_plan)
			production_plan.run_method("update_produced_qty_mwo", self.required_items)
			for i in self.get('required_items'):
				if i.status == "In Process":
					production_plan.run_method("update_status_mwo", "In Process")
					break

	#------------- Insert Items to Child Table ----------------
	def insert_items(self, data):
		self.required_items =  []
		inserted = []
		for i in data:
			row = self.append('required_items', {})
			row.production_item = i.get('item')
			row.item_name = i.get('item_name')
			row.bom_no = i.get('bom')
			row.qty = i.get('qty')
			row.pro_plan = i.get('parent')
			row.wip_warehouse = i.get('wip_warehouse')
			row.fg_warehouse = i.get('fg_warehouse')
			row.planned_start_date = self.production_date
			self.validate_skip_backflush(row)

	#--------------- Create Work Orders ----------------------	
	def before_submit(self):
		for i in self.required_items:
			order = i.as_dict()
			args = {
				"doctype": "Work Order",
				"title": 'New Work Order 1',
				"production_item": order.production_item,
				"qty": order.qty,
				"bom_no": order.bom_no,
				"sales_order": order.sales_order,
				"wip_warehouse": order.wip_warehouse,
				"fg_warehouse": order.fg_warehouse,
				"mwo_ref": self.name,
				"skip_transfer": order.skip_transfer,
				"from_wip_warehouse": order.from_wip_warehouse,
				"scrap_warehouse": order.scrap_warehouse,
				"additional_operating_cost": order.add_cost,
				"planned_start_date": order.planned_start_date
				}
			wo = daffy.get_doc(args)
			wo.insert()
			wo.set_work_order_operations()
			wo.submit()

		self.submit_postprocess()

