# Copyright (c) 2013, NanoInformatics and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

def execute(filters=None):
	columns, data = [], []

	data = get_data(filters)
	columns = get_columns()
	return columns, data


def get_data(filters):
	if filters.get('from_date') and filters.get('to_date'):
		if filters.get('from_date') > filters.get('to_date'):
			daffy.throw("From Date Cannot be Greater than To Date !")
		condition = "where posting_date between '{0}' and '{1}'".format(filters.get('from_date'), filters.get('to_date'))
	if filters.get('branch'):
		condition += " and branch='{0}'".format(filters.get('branch'))

	data = get_invoices(condition)

	'''
	series = ["SW-AS%", "SW-PJ%", "SW-RJ%", "CN%", "AS-DN%"]
	sal_invoices = []
	debit_notes = []
	credit_notes = []
	data = []
		
	for i in series:
		cond = condition + " and name like '{0}'".format(i)
		row = get_row(cond)
		if i.startswith("SW"):
			sal_invoices.append(row)
		elif i.startswith("CN"):
			credit_notes.append(row)
		elif i.startswith("AS"):
			debit_notes.append(row)
	
	
	for i in sal_invoices:
		if i:
			data.append({
				"nature_of_document": "Invoices for outward supply",
				"sr_no_from": i['SALES FIRST']['name'],
				"sr_no_to": i['SALES LAST']['name'],
				"submitted": i['Sub'],
				"cancelled": i['Can']
				})
	for i in debit_notes:
		if i:
			data.append({
				"nature_of_document": "Debit Notes",
				"sr_no_from": i['SALES FIRST']['name'],
				"sr_no_to": i['SALES LAST']['name'],
				"submitted": i['Sub'],
				"cancelled": i['Can']
				})
	for i in credit_notes:
		if i:
			data.append({
				"nature_of_document": "Credit Notes",
				"sr_no_from": i['SALES FIRST']['name'],
				"sr_no_to": i['SALES LAST']['name'],
				"submitted": i['Sub'],
				"cancelled": i['Can']
				})
	'''
	return data


def get_row(cond):
	sales_invoices = daffy.db.sql("""select name, is_return from `tabSales Invoice` {0} order by posting_date desc""".format(cond), as_dict=1)
	submitted = daffy.db.sql("""select count(name) from `tabSales Invoice` {0} and docstatus = 1 order by posting_date desc""".format(cond), as_dict=1)
	cancelled = daffy.db.sql("""select count(name) from `tabSales Invoice` {0} and docstatus = 2 order by posting_date desc""".format(cond), as_dict=1)

	
	if sales_invoices:
		print("\n\n\n\n", sales_invoices, "\n\n\n\n")
		row = {
			"CREDIT NOTES": sales_invoices[0],
			"SALES FIRST": sales_invoices[-1],
			"SALES LAST": sales_invoices[0],
			"Sub": submitted[0]['count(name)'] if submitted else 0,
			"Can": cancelled[0]['count(name)'] if cancelled else 0
			}

		return row

def get_invoices(cond):

	data = []


	sales_invoices = daffy.db.sql("""select name from `tabSales Invoice`
			{0} and is_return=0 order by posting_date desc""".format(cond), as_dict=1)

	sales_invoices_return = daffy.db.sql("""select name from `tabSales Invoice`
			{0} and is_return=1 order by posting_date desc""".format(cond), as_dict=1)

	submitted = daffy.db.sql("""select count(name) as count from `tabSales Invoice`
			{0} and is_return=0 and docstatus = 1 order by posting_date desc""".format(cond), as_dict=1)
	submitted_return = daffy.db.sql("""select count(name) as count from `tabSales Invoice`
			{0} and is_return=1 and docstatus = 1 order by posting_date desc""".format(cond), as_dict=1)

	cancelled = daffy.db.sql("""select count(name) as count from `tabSales Invoice`
			{0} and is_return=0 and docstatus = 2 order by posting_date desc""".format(cond), as_dict=1)
	cancelled_return = daffy.db.sql("""select count(name) as count from `tabSales Invoice`
			{0} and is_return=1 and docstatus = 2 order by posting_date desc""".format(cond), as_dict=1)

	#print("\n\n\n\n#------------------ ", inv_type, " -------------------#\n\n", sales_invoices, "\n\n\n\n")

	
	data.append({
		"nature_of_document": "Invoices for outward supply",
		"sr_no_from": sales_invoices[-1]['name'] if sales_invoices else "",
		"sr_no_to":  sales_invoices[0]['name'] if sales_invoices else "",
		"submitted": submitted[0]['count'] if submitted else 0,
		"cancelled": cancelled[0]['count'] if cancelled else 0
		})
	
	data.append({
		"nature_of_document": "Credit Notes",
		"sr_no_from": sales_invoices_return[-1]['name'] if sales_invoices_return else "",
		"sr_no_to":  sales_invoices_return[0]['name'] if sales_invoices_return else "",
		"submitted": submitted_return[0]['count'] if submitted_return else 0,
		"cancelled": cancelled_return[0]['count'] if cancelled_return else 0
		})

	
	return data





















def get_columns():
	return [
		{
			"fieldname": "nature_of_document",
			"label": "Nature of Document",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "sr_no_from",
			"label": "Sr No From",
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 150
		},
		{
			"fieldname": "sr_no_to",
			"label": "Sr No To",
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 150
		},

		{
			"fieldname": "submitted",
			"label": "Submitted",
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "cancelled",
			"label": "Cancelled",
			"fieldtype": "Data",
			"width": 150
		}
		
	]