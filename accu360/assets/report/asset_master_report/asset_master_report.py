# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt

def execute(filters=None):
	if not filters: filters = {}

	columns = get_columns()
	data = get_assets_and_sub_items(filters)
	return columns, data

def get_columns():
	columns = [{
		'label': _('Asset'),
		'fieldtype': 'Link',
		'fieldname': 'asset',
		'width': 170,
		'options': 'Asset'
	}, {
		'label': _('Asset Name'),
		'fieldtype': 'Data',
		'fieldname': 'asset_name',
		'width': 170
	}, {
		'label': _('Sub Item'),
		'fieldtype': 'Link',
		'fieldname': 'sub_item_name',
		'width': 150,
		'options': 'Sub Item'
	},{
		'label': _('Item Code'),
		'fieldtype': 'Data',
		'fieldname': 'item_code',
		'width': 120,
	},{
		'label': _('Item Name'),
		'fieldtype': 'Data',
		'fieldname': 'item_name',
		'width': 120,
	},{
		'label': _('Position'),
		'fieldtype': 'Data',
		'fieldname': 'position',
		'width': 120
	},{
		'label': _('Model'),
		'fieldtype': 'Data',
		'fieldname': 'model',
		'width': 120
	},{
		'label': _('Make'),
		'fieldtype': 'Data',
		'fieldname': 'make',
		'width': 120
	},{
		'label': _('Capacity'),
		'fieldtype': 'Data',
		'fieldname': 'capacity',
		'width': 120
	},{
		'label': _('Drawing Details'),
		'fieldtype': 'Data',
		'fieldname': 'drawing_details',
		'width': 170
	},{
		'label': _('Technical Details'),
		'fieldtype': 'Data',
		'fieldname': 'technical_details',
		'width': 170
	}]
	return columns

def build_condition(filters):
	cond = ""
	if filters.get('company'):
		cond += "company = '{0}'".format(filters.get('company'))
	if filters.get('company') and filters.get('asset'):
		cond += " and name = '{0}'".format(filters.get('asset'))
	return cond

def get_assets_and_sub_items(filters):
	data = []
	cond = build_condition(filters)
	assets = daffy.db.sql("""select name, asset_name from `tabAsset`
			where {0} order by creation desc""".format(cond), as_dict=1)
	
	for asset in assets:
		data.append({'asset': asset.name,  'asset_name': asset.asset_name, 'indent': 0, 'has_value': True})

		if daffy.db.exists("Sub Item", {"asset_name": asset.name}):
			sub_item = daffy.db.get_value('Sub Item', {'asset_name': asset.name}, ['name'])
			items = daffy.db.sql("""
				select
					s.name as sub_item_name, sii.item_name, sii.item_description, sii.position,
					sii.technical_details, sii.model, sii.make, sii.capacity,
					sii.drawing_details
				from
					`tabSub Item` s
				join
					`tabSub Items Item` sii
				on
					s.name = sii.parent
				where
					s.name = %s""", (sub_item), as_dict=1)
			
			for item in items:
				row = {
					"sub_item_name": item.sub_item_name,
					"item_code": item.item_name,
					"item_name": item.item_description,
					"position": item.position,
					"technical_details": item.technical_details,
					"model": item.model,
					"make": item.make,
					"capacity": item.capacity,
					"drawing_details": item.drawing_details,
					'indent': 1,
					'has_value': True
				}

				data.append(row)
	return data
