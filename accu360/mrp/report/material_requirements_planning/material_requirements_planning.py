# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import cstr, cint, flt, getdate, date_diff, add_to_date, add_days
from daffy import msgprint, _
from calendar import monthrange
from datetime import date, timedelta

def execute(filters=None):
	if not filters: filters = {}
	weeks, months = validate_filters(filters)
	columns, data = get_data_(filters, weeks=weeks, months=months)
	return columns, data

def get_data_(filters, weeks=[], months=[]):
	data = []
	data_dict = {}
	inserted_ = []
	columns = get_columns()

	# ---------- Week Wise ---------
	for i in weeks:
		s_query, de_query = build_condition(filters, i.get('start_date'), i.get('end_date'))

		sq_res = daffy.db.sql(s_query, as_dict=1)
		dq_res = daffy.db.sql(de_query, as_dict=1)

		key1 = str("W") + str(i.get('Week')) + str("-Supply")
		key2 = str("W") + str(i.get('Week')) + str("-Demand")
		key3 = str("W") + str(i.get('Week'))+str("-Stock")

		# --- Supply ---
		for item in sq_res:
			if not item.item_code is None:
				if not item.item_code in inserted_:
					inserted_.append(item.item_code)
					data.append({"item_code": item.item_code})
				for dct in data:
					if dct.get('item_code') == item.item_code:
						dct[key1] = item.qty
		# --- Demand ---
		for item in dq_res:
			if not item.item_code is None:
				if not item.item_code in inserted_:
					inserted_.append(item.item_code)
					data.append({"item_code": item.item_code})
				for dct in data:
					if dct.get('item_code') == item.item_code:
						dct[key2] = item.qty
		columns.append({
			'label': _(key1),
			'fieldtype': 'Float',
			'fieldname': "".join(key1),
			'width': 100
		})
		columns.append({
			'label': _(key2),
			'fieldtype': 'Float',
			'fieldname': "".join(key2),
			'width': 100
		})
		columns.append({
			'label': _(key3),
			'fieldtype': 'Float',
			'fieldname': "".join(key3),
			'width': 100
		})

		for sb in data:
			total_demand = 0
			if i.get('Week') >= 1:
				for lka in sb:
					if lka.endswith("Demand") and int(lka[1]) < i.get('Week'):
						total_demand += sb.get(lka, 0)
			sb[key1] = sb.get(key1, 0) - total_demand
			sb[key3] = sb.get(key1, 0) - sb.get(key2, 0)
			sb['ending_stock'] = sb[key3]
	
	# ---------- Month Wise ---------
	for i in months:
		s_query, de_query = build_condition(filters, i.get('start_date'), i.get('end_date'))

		sq_res = daffy.db.sql(s_query, as_dict=1)
		dq_res = daffy.db.sql(de_query, as_dict=1)

		key1 = str("M") + str(i.get('Month'))+str("-Supply")
		key2 = str("M") + str(i.get('Month'))+str("-Demand")
		key3 = str("M") + str(i.get('Month'))+str("-Stock")
		
		# --- Supply ---
		for item in sq_res:
			if not item.item_code is None:
				if not item.item_code in inserted_:
					inserted_.append(item.item_code)
					data.append({"item_code": item.item_code})
				for dct in data:
					if dct.get('item_code') == item.item_code:
						dct[key1] = item.qty	
		# --- Demand ---
		for item in dq_res:
			if not item.item_code is None:
				if not item.item_code in inserted_:
					inserted_.append(item.item_code)
					data.append({"item_code": item.item_code})
				for dct in data:
					if dct.get('item_code') == item.item_code:
						dct[key2] = item.qty
		columns.append({
			'label': _(key1),
			'fieldtype': 'Float',
			'fieldname': "".join(key1),
			'width': 100
		})
		columns.append({
			'label': _(key2),
			'fieldtype': 'Float',
			'fieldname': "".join(key2),
			'width': 100
		})
		columns.append({
			'label': _(key3),
			'fieldtype': 'Float',
			'fieldname': "".join(key3),
			'width': 100
		})

		for sb in data:
			total_demand = 0
			if i.get('Month') >= 1:
				for lka in sb:
					if lka.endswith("Demand") and int(lka[1]) < i.get('Month'):
						total_demand += sb.get(lka, 0)
			sb[key1] = sb.get(key1, 0) - total_demand
			sb[key3] = sb.get(key1, 0) - sb.get(key2, 0)
			sb['ending_stock'] = sb[key3]


	columns.append({
		'label': _('Ending Stock'),
		'fieldtype': 'Float',
		'fieldname': "ending_stock",
		'width': 100
	})

	return columns, data


def validate_filters(filters):
	sdate = daffy.utils.getdate(filters.get('from_date'))
	edate = daffy.utils.getdate(filters.get('to_date'))
	dates = [sdate+timedelta(days=x) for x in range((edate-sdate).days+1)]

	if filters.get('type') == "Weekly" and date_diff(edate, sdate) < 7:
		daffy.throw("Selected range is too small !")
	elif filters.get('type') == "Monthly" and date_diff(edate, sdate) < 30:
		daffy.throw("Selected range is too small !")

	elif date_diff(edate, sdate) == 0:
		return [], []

	weeks = []
	months = []
	start_date = ""

	if filters.get('type') == "Weekly":
		for i, j in enumerate(dates):
			if not start_date:
				start_date = dates[0]
			now_date = add_to_date(start_date, weeks=1)

			if now_date in dates:
				weeks.append({"Week": i, "start_date": start_date, "end_date": add_days(now_date, -1)})
				start_date = now_date
			else:
				weeks.append({"Week": i, "start_date": start_date, "end_date": dates[-1]})
				start_date = now_date
				break

	# If not betwn use <=
	if filters.get('type') == "Monthly":
		for i, j in enumerate(dates):
			if not start_date:
				start_date = dates[0]
			now_date = add_to_date(start_date, months=1)

			if now_date in dates:
				months.append({"Month": i, "start_date": start_date, "end_date": add_days(now_date, -1)})
				start_date = now_date
			else:
				months.append({"Month": i, "start_date": start_date, "end_date": dates[-1]})
				start_date = now_date
				break

	return weeks, months
			

def build_condition(filters, start_date, end_date):
	cond = []
	demand_cond = []
	
	#------------ Supply Condition -----------------
	cond.append("""select item_code, sum(qty) as qty, parent from
			(select poi.item_code, poi.qty, poi.parent as parent from `tabPurchase Order Item`
				poi join `tabPurchase Order` po on poi.parent=po.name where po.docstatus=1
				and po.status='To Receive and Bill' and per_received = 0""")

	if filters.get('company'):
		cond.append(" and po.company = '{}'".format(filters.get('company')))

	if filters.get('item'):
		cond.append(" and poi.item_code = '{}'".format(filters.get('item')))
	if filters.get('item_group'):
		cond.append(" and poi.item_group ='{}'".format(filters.get('item_group')))
	cond.append(""" and poi.schedule_date <= '{0}'""".format(end_date))
	
	if filters.get('include_purchase_quotation'):
		cond.append(""" \nUNION
			select sqi.item_code, sqi.qty, sqi.parent as parent from `tabSupplier Quotation Item` sqi
			join `tabSupplier Quotation` sq on sqi.parent=sq.name where sqi.parent not in
			(select supplier_quotation from `tabPurchase Order Item`
			where supplier_quotation is not null and docstatus=1) and sq.docstatus=1""")

		if filters.get('company'):
			cond.append(" and sq.company = '{}'".format(filters.get('company')))
		if filters.get('item'):
			cond.append(" and sqi.item_code = '{}'".format(filters.get('item')))
		if filters.get('item_group'):
			cond.append(" and sqi.item_group ='{}'".format(filters.get('item_group')))

		cond.append(""" and ADDDATE(sq.transaction_date, sqi.lead_time_days) <= '{0}'""".format(end_date))


	cond.append(""" \nUNION 
			select wo.production_item as item_code, sum(wo.qty - wo.produced_qty) as qty,
			wo.name as parent from `tabWork Order` wo join `tabItem` item on wo.production_item=item.item_code
			where wo.status not in ("Stopped", "Completed") and wo.docstatus=1 and wo.qty > wo.produced_qty""")

	if filters.get('company'):
		cond.append(" and wo.company = '{}'".format(filters.get('company')))
	if filters.get('item'):
		cond.append(" and item.item_code = '{}'".format(filters.get('item')))
	if filters.get('item_group'):
		cond.append(" and item.item_group ='{}'".format(filters.get('item_group')))

	cond.append(""" and wo.planned_start_date <= '{0}'""".format(end_date))

	# ------------ Don't Touch - Stock Reconciliation issue ------------
	cond.append(""" UNION
		select sle.item_code as item_code, (select qty_after_transaction from `tabStock Ledger Entry`
		where item_code = sle.item_code and warehouse=sle.warehouse""")
	cond.append(""" and posting_date <= '{0}'""".format(end_date))
	cond.append(""" order by timestamp(posting_date, posting_time) desc limit 1) as qty, 
		sle.voucher_no as parent from `tabStock Ledger Entry` sle join `tabItem` itm on sle.item_code=itm.item_code
		""")
	if filters.get('company'):
		cond.append(" where sle.company = '{}'".format(filters.get('company')))
	if filters.get('item'):
		cond.append(" and sle.item_code = '{}'".format(filters.get('item')))
	if filters.get('item_group'):
		cond.append(" and itm.item_group ='{}'".format(filters.get('item_group')))

	cond.append(""" and sle.posting_date <= '{0}'""".format(end_date))
	cond.append(""" group by sle.item_code, sle.warehouse""")

	cond.append("""\n\n) t group by item_code""")


	#------------ Demand Condition -----------------
	demand_cond.append("""select item_code, sum(qty) as qty from 
			(select soi.item_code as item_code, CASE 
					WHEN soi.qty = soi.returned_qty THEN soi.qty
					WHEN soi.qty > soi.returned_qty THEN soi.qty - soi.returned_qty
				END as qty, soi.parent as parent
			from `tabSales Order Item` soi join `tabSales Order` so on soi.parent=so.name
			where so.docstatus=1 and so.status='To Deliver and Bill'""")


	if filters.get('company'):
		demand_cond.append(" and so.company = '{}'".format(filters.get('company')))
	if filters.get('item'):
		demand_cond.append(" and soi.item_code = '{}'".format(filters.get('item')))
	if filters.get('item_group'):
		demand_cond.append(" and soi.item_group ='{}'".format(filters.get('item_group')))
	demand_cond.append(""" and soi.delivery_date between '{0}' and '{1}'""".format(start_date, end_date))

	if filters.get('include_sales_quotation'):
		demand_cond.append(""" \nUNION
			select qi.item_code as item_code, qi.qty as qty, qi.parent as parent
			from `tabQuotation Item` qi join `tabQuotation` q on qi.parent=q.name
			where qi.parent not in (select prevdoc_docname from `tabSales Order Item`
			where prevdoc_docname is not null and docstatus=1) and q.docstatus=1""")

		if filters.get('company'):
			demand_cond.append(" and q.company = '{}'".format(filters.get('company')))
		if filters.get('item'):
			demand_cond.append(" and qi.item_code = '{}'".format(filters.get('item')))
		if filters.get('item_group'):
			demand_cond.append(" and qi.item_group ='{}'".format(filters.get('item_group')))
		demand_cond.append(""" and q.transaction_date between '{0}' and '{1}'""".format(start_date, end_date))

	demand_cond.append("""\n\n) t group by item_code""")

	return "".join(cond), "".join(demand_cond)


def get_columns():
	columns = [{
		'label': _('Item Code'),
		'fieldtype': 'Link',
		'fieldname': 'item_code',
		'width': 170,
		'options': 'Item'
	}]
	return columns
