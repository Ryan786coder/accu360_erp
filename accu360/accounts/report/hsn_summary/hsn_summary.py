# Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt
import pandas as pd
import numpy as np
from itertools import groupby

def execute(filters=None):
	if not filters: filters = {}
	filters.update({"from_date": filters.get("date_range") and filters.get("date_range")[0], "to_date": filters.get("date_range") and filters.get("date_range")[1]})
	columns = get_columns()
	data = get_data(filters, columns)

	return columns, data

def get_columns():
	return [
		{
			'label': _('HSN'),
			'fieldname': 'gst_hsn_code',
			'fieldtype': 'Link',
			'options': 'GST HSN Code',
			'width': 100
		},
		{
			'label': _('Description'),
			'fieldname': 'desc',
			'fieldtype': 'Data',
			'width': 100
		},
		{
			'label': _('UQC'),
			'fieldname': 'uom',
			'fieldtype': 'Link',
			'options': 'UOM',
			'width': 100
		},
		{
			'label': _('Total Quantity'),
			'fieldname': 'qty',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 120
		},
		{
			'label': _('Total Value'),
			'fieldname': 'total_value',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 120
		},
		{
			'label': _('Rate'),
			'fieldname': 'tax_rate',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 100
		},
		{
			'label': _('Taxable Value'),
			'fieldname': 'amount',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 140
		},
		{
			'label': _('Integrated Tax Amount'),
			'fieldname': 'igst',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 150
		},
		{
			'label': _('Central Tax Amount'),
			'fieldname': 'cgst',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 150
		},
		{
			'label': _('State/UT Tax Rate'),
			'fieldname': 'sgst',
			'fieldtype': 'Float',
			'precision': 2,
			'width': 150
		}
		
	]
	
	return []

def get_data(filters, columns):

	data = []
	data_ = []
	from_date = filters.get('from_date')
	to_date = filters.get('to_date')
	
	item_list = get_items(filters)
	company_currency = daffy.get_cached_value('Company',  filters.get('company'),  'default_currency')
	from accu360.accounts.report.item_wise_sales_register.item_wise_sales_register import get_tax_accounts
	columns_ = []
	
	itemised_tax, tax_columns = get_tax_accounts(item_list, columns_, company_currency)
	for i in item_list:
		if itemised_tax.get(i.name):
			igst, sgst, cgst = 0,0,0
			
			item_tax = itemised_tax.get(i.name)
			if item_tax.get('CGST Payable'):
				cgst = item_tax.get('CGST Payable').get('tax_amount')
			if item_tax.get('SGST Payable'):
				sgst = item_tax.get('SGST Payable').get('tax_amount')
			if item_tax.get('IGST Payable'):
				igst = item_tax.get('IGST Payable').get('tax_amount')
			row = {
				"gst_hsn_code": i.gst_hsn_code,
				"desc": "",
				"uom": i.uom,
				"qty": i.qty,
				"total_value": i.base_net_amount+cgst+sgst+igst,
				"tax_rate": i.base_net_amount,
				"amount": i.base_net_amount,
				"igst": igst,
				"cgst": cgst,
				"sgst": sgst
				
				}
			data_.append(row)

	pd.set_option("display.max_rows",None, "display.max_columns", None)
	if data_:
		df = pd.DataFrame(data_)
		df = df.groupby(['gst_hsn_code', 'uom'], as_index=False)['qty', 'total_value', 'tax_rate' , 'amount', 'igst' ,'cgst', 'sgst'].sum()
		data_ = df.values.tolist()
	
	for i in data_:
		row = {
			"gst_hsn_code": i[0],
			"uom": i[1],
			"qty": i[2],
			"total_value": i[3] if i[3] else 0,
			"tax_rate": (i[8]/i[4])*100 if i[8] else (i[6]/i[4])*100,
			"amount": i[5] if i[5] else 0,
			"igst": i[6] if i[6] else 0,
			"cgst": i[7] if i[7] else 0,
			"sgst": i[8] if i[8] else 0
			}
		data.append(row)
	return data

def get_items(filters, additional_query_columns=None):
	conditions = get_conditions(filters)
	return daffy.db.sql("""
		select
			`tabSales Invoice Item`.name, `tabSales Invoice Item`.parent,
			`tabSales Invoice Item`.gst_hsn_code, 
			`tabSales Invoice`.posting_date, `tabSales Invoice`.debit_to,
			`tabSales Invoice`.project, `tabSales Invoice`.customer, `tabSales Invoice`.remarks,
			`tabSales Invoice`.territory, `tabSales Invoice`.company, `tabSales Invoice`.total,
			`tabSales Invoice Item`.item_code, `tabSales Invoice Item`.description,
			`tabSales Invoice Item`.`item_name`, `tabSales Invoice Item`.`item_group`,
			`tabSales Invoice Item`.sales_order, `tabSales Invoice Item`.delivery_note,
			`tabSales Invoice Item`.income_account, `tabSales Invoice Item`.cost_center,
			`tabSales Invoice Item`.stock_qty, `tabSales Invoice Item`.stock_uom,
			`tabSales Invoice Item`.base_net_rate, `tabSales Invoice Item`.base_net_amount,
			`tabSales Invoice`.customer_name, `tabSales Invoice`.customer_group, `tabSales Invoice Item`.so_detail,
			`tabSales Invoice`.update_stock, `tabSales Invoice Item`.uom, `tabSales Invoice Item`.qty {0}
		from `tabSales Invoice`, `tabSales Invoice Item`
		where `tabSales Invoice`.name = `tabSales Invoice Item`.parent
			and `tabSales Invoice`.docstatus = 1 and `tabSales Invoice`.is_return != 1 {1}
		""".format(additional_query_columns or '', conditions), filters, as_dict=1)

def get_conditions(filters):
	conditions = ""

	for opts in (("company", " and company=%(company)s"),
		("customer", " and `tabSales Invoice`.customer = %(customer)s"),
		("item_code", " and `tabSales Invoice Item`.item_code = %(item_code)s"),
		("from_date", " and `tabSales Invoice`.posting_date>=%(from_date)s"),
		("to_date", " and `tabSales Invoice`.posting_date<=%(to_date)s")):
			if filters.get(opts[0]):
				conditions += opts[1]

	return conditions