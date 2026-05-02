from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('Sales Order')
	daffy.reload_doctype('Sales Invoice')
	daffy.reload_doctype('Quotation')
	daffy.reload_doctype('Delivery Note')

	doctype_list = ['Sales Order Item', 'Delivery Note Item', 'Quotation Item', 'Sales Invoice Item']

	for doctype in doctype_list:
		daffy.reload_doctype(doctype)
		daffy.db.sql("""update `tab{doctype}` 
		 		set uom = stock_uom, conversion_factor = 1, stock_qty = qty""".format(doctype=doctype))