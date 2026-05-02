# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import print_function, unicode_literals

import daffy, random, accu360
from daffy.desk import query_report
from accu360.stock.stock_ledger import NegativeStockError
from accu360.stock.doctype.serial_no.serial_no import SerialNoRequiredError, SerialNoQtyError
from accu360.stock.doctype.batch.batch import UnableToSelectBatchError
from accu360.stock.doctype.delivery_note.delivery_note import make_sales_return
from accu360.stock.doctype.purchase_receipt.purchase_receipt import make_purchase_return

def work():
	daffy.set_user(daffy.db.get_global('demo_manufacturing_user'))

	make_purchase_receipt()
	make_delivery_note()
	make_stock_reconciliation()
	submit_draft_stock_entries()
	make_sales_return_records()
	make_purchase_return_records()

def make_purchase_receipt():
	if random.random() < 0.6:
		from accu360.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
		report = "Purchase Order Items To Be Received"
		po_list =list(set([r[0] for r in query_report.run(report)["result"] if r[0]!="Total"]))[:random.randint(1, 10)]
		for po in po_list:
			pr = daffy.get_doc(make_purchase_receipt(po))

			if pr.is_subcontracted=="Yes":
				pr.supplier_warehouse = "Supplier - WPL"

			pr.posting_date = daffy.flags.current_date
			pr.insert()
			try:
				pr.submit()
			except NegativeStockError:
				print('Negative stock for {0}'.format(po))
				pass
			daffy.db.commit()

def make_delivery_note():
	# make purchase requests

	# make delivery notes (if possible)
	if random.random() < 0.6:
		from accu360.selling.doctype.sales_order.sales_order import make_delivery_note
		report = "Ordered Items To Be Delivered"
		for so in list(set([r[0] for r in query_report.run(report)["result"]
			if r[0]!="Total"]))[:random.randint(1, 3)]:
			dn = daffy.get_doc(make_delivery_note(so))
			dn.posting_date = daffy.flags.current_date
			for d in dn.get("items"):
				if not d.expense_account:
					d.expense_account = ("Cost of Goods Sold - {0}".format(
						daffy.get_cached_value('Company',  dn.company,  'abbr')))

			try:
				dn.insert()
				dn.submit()
				daffy.db.commit()
			except (NegativeStockError, SerialNoRequiredError, SerialNoQtyError, UnableToSelectBatchError):
				daffy.db.rollback()

def make_stock_reconciliation():
	# random set some items as damaged
	from accu360.stock.doctype.stock_reconciliation.stock_reconciliation \
		import OpeningEntryAccountError, EmptyStockReconciliationItemsError

	if random.random() < 0.4:
		stock_reco = daffy.new_doc("Stock Reconciliation")
		stock_reco.posting_date = daffy.flags.current_date
		stock_reco.company = accu360.get_default_company()
		stock_reco.get_items_for("Stores - WPL")
		if stock_reco.items:
			for item in stock_reco.items:
				if item.qty:
					item.qty = item.qty - round(random.randint(1, item.qty))
			try:
				stock_reco.insert(ignore_permissions=True)
				stock_reco.submit()
				daffy.db.commit()
			except OpeningEntryAccountError:
				daffy.db.rollback()
			except EmptyStockReconciliationItemsError:
				daffy.db.rollback()

def submit_draft_stock_entries():
	from accu360.stock.doctype.stock_entry.stock_entry import IncorrectValuationRateError, \
		DuplicateEntryForWorkOrderError, OperationsNotCompleteError

	# try posting older drafts (if exists)
	daffy.db.commit()
	for st in daffy.db.get_values("Stock Entry", {"docstatus":0}, "name"):
		try:
			ste = daffy.get_doc("Stock Entry", st[0])
			ste.posting_date = daffy.flags.current_date
			ste.save()
			ste.submit()
			daffy.db.commit()
		except (NegativeStockError, IncorrectValuationRateError, DuplicateEntryForWorkOrderError,
			OperationsNotCompleteError):
			daffy.db.rollback()

def make_sales_return_records():
	if random.random() < 0.1:
		for data in daffy.get_all('Delivery Note', fields=["name"], filters={"docstatus": 1}):
			if random.random() < 0.1:
				try:
					dn = make_sales_return(data.name)
					dn.insert()
					dn.submit()
					daffy.db.commit()
				except Exception:
					daffy.db.rollback()

def make_purchase_return_records():
	if random.random() < 0.1:
		for data in daffy.get_all('Purchase Receipt', fields=["name"], filters={"docstatus": 1}):
			if random.random() < 0.1:
				try:
					pr = make_purchase_return(data.name)
					pr.insert()
					pr.submit()
					daffy.db.commit()
				except Exception:
					daffy.db.rollback()
