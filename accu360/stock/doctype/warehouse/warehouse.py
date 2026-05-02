# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy, accu360
from daffy.utils import cint, flt
from daffy import throw, _
from collections import defaultdict
from daffy.utils.nestedset import NestedSet
from accu360.stock import get_warehouse_account
from daffy.contacts.address_and_contact import load_address_and_contact

class Warehouse(NestedSet):
	nsm_parent_field = 'parent_warehouse'

	def autoname(self):
		if self.company:
			suffix = " - " + daffy.get_cached_value('Company',  self.company,  "abbr")
			if not self.warehouse_name.endswith(suffix):
				self.name = self.warehouse_name + suffix
		else:
			self.name = self.warehouse_name

	def onload(self):
		'''load account name for General Ledger Report'''
		if self.company and cint(daffy.db.get_value("Company", self.company, "enable_perpetual_inventory")):
			account = self.account or get_warehouse_account(self)

			if account:
				self.set_onload('account', account)
		load_address_and_contact(self)

	def on_update(self):
		self.update_nsm_model()

	def update_nsm_model(self):
		daffy.utils.nestedset.update_nsm(self)

	def on_trash(self):
		# delete bin
		bins = daffy.db.sql("select * from `tabBin` where warehouse = %s",
			self.name, as_dict=1)
		for d in bins:
			if d['actual_qty'] or d['reserved_qty'] or d['ordered_qty'] or \
					d['indented_qty'] or d['projected_qty'] or d['planned_qty']:
				throw(_("Warehouse {0} can not be deleted as quantity exists for Item {1}").format(self.name, d['item_code']))
			else:
				daffy.db.sql("delete from `tabBin` where name = %s", d['name'])

		if self.check_if_sle_exists():
			throw(_("Warehouse can not be deleted as stock ledger entry exists for this warehouse."))

		if self.check_if_child_exists():
			throw(_("Child warehouse exists for this warehouse. You can not delete this warehouse."))

		self.update_nsm_model()

	def check_if_sle_exists(self):
		return daffy.db.sql("""select name from `tabStock Ledger Entry`
			where warehouse = %s limit 1""", self.name)

	def check_if_child_exists(self):
		return daffy.db.sql("""select name from `tabWarehouse`
			where parent_warehouse = %s limit 1""", self.name)

	def before_rename(self, old_name, new_name, merge=False):
		super(Warehouse, self).before_rename(old_name, new_name, merge)

		# Add company abbr if not provided
		new_warehouse = accu360.encode_company_abbr(new_name, self.company)

		if merge:
			if not daffy.db.exists("Warehouse", new_warehouse):
				daffy.throw(_("Warehouse {0} does not exist").format(new_warehouse))

			if self.company != daffy.db.get_value("Warehouse", new_warehouse, "company"):
				daffy.throw(_("Both Warehouse must belong to same Company"))

		return new_warehouse

	def after_rename(self, old_name, new_name, merge=False):
		super(Warehouse, self).after_rename(old_name, new_name, merge)

		new_warehouse_name = self.get_new_warehouse_name_without_abbr(new_name)
		self.db_set("warehouse_name", new_warehouse_name)

		if merge:
			self.recalculate_bin_qty(new_name)

	def get_new_warehouse_name_without_abbr(self, name):
		company_abbr = daffy.get_cached_value('Company',  self.company,  "abbr")
		parts = name.rsplit(" - ", 1)

		if parts[-1].lower() == company_abbr.lower():
			name = parts[0]

		return name

	def recalculate_bin_qty(self, new_name):
		from accu360.stock.stock_balance import repost_stock
		daffy.db.auto_commit_on_many_writes = 1
		existing_allow_negative_stock = daffy.db.get_value("Stock Settings", None, "allow_negative_stock")
		daffy.db.set_value("Stock Settings", None, "allow_negative_stock", 1)

		repost_stock_for_items = daffy.db.sql_list("""select distinct item_code
			from tabBin where warehouse=%s""", new_name)

		# Delete all existing bins to avoid duplicate bins for the same item and warehouse
		daffy.db.sql("delete from `tabBin` where warehouse=%s", new_name)

		for item_code in repost_stock_for_items:
			repost_stock(item_code, new_name)

		daffy.db.set_value("Stock Settings", None, "allow_negative_stock", existing_allow_negative_stock)
		daffy.db.auto_commit_on_many_writes = 0

	def convert_to_group_or_ledger(self):
		if self.is_group:
			self.convert_to_ledger()
		else:
			self.convert_to_group()

	def convert_to_ledger(self):
		if self.check_if_child_exists():
			daffy.throw(_("Warehouses with child nodes cannot be converted to ledger"))
		elif self.check_if_sle_exists():
			throw(_("Warehouses with existing transaction can not be converted to ledger."))
		else:
			self.is_group = 0
			self.save()
			return 1

	def convert_to_group(self):
		if self.check_if_sle_exists():
			throw(_("Warehouses with existing transaction can not be converted to group."))
		else:
			self.is_group = 1
			self.save()
			return 1

@daffy.whitelist()
def get_children(doctype, parent=None, company=None, is_root=False):
	if is_root:
		parent = ""

	fields = ['name as value', 'is_group as expandable']
	filters = [
		['docstatus', '<', '2'],
		['ifnull(`parent_warehouse`, "")', '=', parent],
		['company', 'in', (company, None,'')]
	]

	warehouses = daffy.get_list(doctype, fields=fields, filters=filters, order_by='name')

	company_currency = ''
	if company:
		company_currency = daffy.get_cached_value('Company', company, 'default_currency')

	warehouse_wise_value = get_warehouse_wise_stock_value(company)

	# return warehouses
	for wh in warehouses:
		wh["balance"] = warehouse_wise_value.get(wh.value)
		if company_currency:
			wh["company_currency"] = company_currency
	return warehouses

def get_warehouse_wise_stock_value(company):
	warehouses = daffy.get_all('Warehouse',
		fields = ['name', 'parent_warehouse'], filters = {'company': company})
	parent_warehouse = {d.name : d.parent_warehouse for d in warehouses}

	filters = {'warehouse': ('in', [data.name for data in warehouses])}
	bin_data = daffy.get_all('Bin', fields = ['sum(stock_value) as stock_value', 'warehouse'],
		filters = filters, group_by = 'warehouse')

	warehouse_wise_stock_value = defaultdict(float)
	for row in bin_data:
		if not row.stock_value:
			continue

		warehouse_wise_stock_value[row.warehouse] = row.stock_value
		update_value_in_parent_warehouse(warehouse_wise_stock_value,
			parent_warehouse, row.warehouse, row.stock_value)

	return warehouse_wise_stock_value

def update_value_in_parent_warehouse(warehouse_wise_stock_value, parent_warehouse_dict, warehouse, stock_value):
	parent_warehouse = parent_warehouse_dict.get(warehouse)
	if not parent_warehouse:
		return

	warehouse_wise_stock_value[parent_warehouse] += flt(stock_value)
	update_value_in_parent_warehouse(warehouse_wise_stock_value, parent_warehouse_dict,
		parent_warehouse, stock_value)

@daffy.whitelist()
def add_node():
	from daffy.desk.treeview import make_tree_args
	args = make_tree_args(**daffy.form_dict)

	if cint(args.is_root):
		args.parent_warehouse = None

	daffy.get_doc(args).insert()

@daffy.whitelist()
def convert_to_group_or_ledger():
	args = daffy.form_dict
	return daffy.get_doc("Warehouse", args.docname).convert_to_group_or_ledger()

def get_child_warehouses(warehouse):
	lft, rgt = daffy.get_cached_value("Warehouse", warehouse, ["lft", "rgt"])

	return daffy.db.sql_list("""select name from `tabWarehouse`
		where lft >= %s and rgt <= %s""", (lft, rgt))

def get_warehouses_based_on_account(account, company=None):
	warehouses = []
	for d in daffy.get_all("Warehouse", fields = ["name", "is_group"],
		filters = {"account": account}):
		if d.is_group:
			warehouses.extend(get_child_warehouses(d.name))
		else:
			warehouses.append(d.name)

	if (not warehouses and company and
		daffy.get_cached_value("Company", company, "default_inventory_account") == account):
		warehouses = [d.name for d in daffy.get_all("Warehouse", filters={'is_group': 0})]

	if not warehouses:
		daffy.throw(_("Warehouse not found against the account {0}")
			.format(account))

	return warehouses