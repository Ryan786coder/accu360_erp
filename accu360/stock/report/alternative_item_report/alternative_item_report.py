# Copyright (c) 2013, NanoInformatics and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

def execute(filters=None):
	columns = get_columns()
	data =  get_data(filters)
	return columns, data

def get_columns():
	return [
		{
			"fieldname": "item_code",
			"label": "Item Code",
			"fieldtype": "Link",
			"options": "Item",
			"width": 200
		},
		{
			"fieldname": "item_name",
			"label": "Item Name",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "stock_item",
			"label": "Qty",
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "alternative_item_name",
			"label": "Alternative Item Name",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "two_way",
			"label": "Two Way",
			"fieldtype": "Data",
			"width": 100
		},

		{
			"fieldname": "warehouse",
			"label": "Warehouse",
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "stock",
			"label": "Qty",
			"fieldtype": "Data",
			"width": 150
		}
		
	]


def get_stock(item):
	return daffy.db.sql("select actual_qty, warehouse from `tabBin` where item_code = %s", (item), as_dict=1)
	

def get_data(filters):

	data = []
	items = daffy.db.sql("""select item_code, item_name, allow_alternative_item from `tabItem`""", as_dict=1)

	for i in items:
		if i.allow_alternative_item == 1:
			stock = daffy.db.get_value("Bin", {"item_code": i.item_code, "warehouse": filters.get('warehouse')}, 'actual_qty')
			data.append({"item_code": i.item_code, "item_name": i.item_name, "stock_item": stock if stock else 0, 'indent': 0, 'has_value': True})

			alter_items = daffy.db.sql("""select item_code, alternative_item_code, alternative_item_name, two_way from `tabItem Alternative` where item_code=%s""", (i.item_code), as_dict=1)
			
			for k in alter_items:
				data.append({"alternative_item_name": k.alternative_item_name, "two_way": "Yes" if k.two_way else "No", 'indent': 1, 'has_value': True})
				stock = get_stock(k.alternative_item_code)
				for qt in stock:
					if qt.actual_qty > 0:
						if len(stock) > 1:
							data.append({"warehouse": qt.warehouse, "stock": qt.actual_qty, 'indent': 1, 'has_value': True})
						else:
							data.append({"warehouse": qt.warehouse, "stock": qt.actual_qty, 'indent': 0, 'has_value': True})
							
					
		

	return data
	
