# Copyright (c) 2013, NanoInformatics and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt

def execute(filters=None):
	if not filters: filters = {}

	columns = get_columns()
	data = get_employees(filters)

	return columns, data

def get_columns():
	return [
		_("Invoice Date") + ":Data:100", _("Name of Party") + ":Data:250", _("GSTIN of Party")+ ":Data:200",
		_("Invoice Number") + ":Link/Sales Invoice:200", _("Company GSTIN") + ":Data:200",
		_("Place Of Supply") + ":Data:150", _("Warehouse") + ":Data:150", _("Branch") + ":Data:150", _("Net Total") + ":Data:150", _("Additional Discount Amount") + ":Float:100",_("Item Tax Rate") + ":Data:100", _("SGST") + ":Float:150",
		 _("CGST") + ":Float:150",  _("IGST") + ":Float:150",  _("Total Invoice Amount") + ":Float:150"
	]

def get_employees(filters):
	conditions, start_date, end_date = get_conditions(filters)

	query = """select a.posting_date as 'Invoice Date:Data:100',
		a.supplier_name as 'Name of Party:Data:250',
		a.supplier_gstin as 'GSTIN of Party:Data:200',
		a.name as 'Invoice Number:Link/Purchase Invoice:200',
		a.company_gstin as 'Company GSTIN:Data:200',
		a.place_of_supply as 'Place Of Supply:Data:150',
		a.set_warehouse as 'Warehouse:Data:150',
		a.branch as 'Branch:Data:150',
		(case when count(b.item_tax_template)=1 then b.net_amount
		     when count(b.item_tax_template)>1 then sum(b.net_amount)
			 else 0 end) as 'Net Total:Float:100',
		a.discount_amount as 'Additional Discount Amount:Float:100',
		b.item_tax_template as 'Item Tax Rate:Data:100',
		(case when b.item_tax_template='SCGST 18% Purchase' then (sum(b.net_amount)*0.18)/2
      		when b.item_tax_template='SCGST 12% Purchase' then (sum(b.net_amount)*0.12)/2
      		when b.item_tax_template='SCGST 5% Purchase' then (sum(b.net_amount)*0.05)/2
      		else 0 end) as 'SGST:Float:150',
		(case when b.item_tax_template='SCGST 18% Purchase' then (sum(b.net_amount)*0.18)/2
     		when b.item_tax_template='SCGST 12% Purchase' then (sum(b.net_amount)*0.12)/2
      		when b.item_tax_template="SCGST 5% Purchase" then (sum(b.net_amount)*0.05)/2
      		else 0 end) as 'CGST:Float:150',
		(case when b.item_tax_template='IGST 18% Purchase' then sum(b.net_amount)*0.18
      		when b.item_tax_template='IGST 12% Purchase' then sum(b.net_amount)*0.12
      		when b.item_tax_template='IGST 5% Purchase' then sum(b.net_amount)*0.05
      		else 0 end) as 'IGST:Float:150',
		a.rounded_total as 'Total Invoice Amount:Float:150'
		from `tabPurchase Invoice` a join `tabPurchase Invoice Item` b on a.name=b.parent
		where a.posting_date >= '{0}' and a.posting_date <= '{1}' and a.status!='Cancelled'
		group by b.item_tax_template,a.name
		order by a.name""".format(start_date, end_date)

	return daffy.db.sql(query, as_list=1)

def get_conditions(filters):
	conditions = ""
	start_date = ""
	end_date = ""

	if filters.get("start_date"):
		start_date = filters.get("start_date")
	if filters.get("end_date"):
		end_date = filters.get("end_date")


	if filters.get("company"): conditions += " and company = '%s'" % \
		filters["company"].replace("'", "\\'")

	return conditions, start_date, end_date