# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt

def execute(filters=None):
	if not filters: filters = {}

	columns = get_columns()
	data = get_asset_maintenance_tasks(filters)
	return columns, data

def get_columns():
	columns = [{
		'label': _('Asset Maintenance'),
		'fieldtype': 'Link',
		'fieldname': 'asset_maintenance',
		'width': 170,
		'options': 'Asset Maintenance'
	}, {
		'label': _('Asset Name'),
		'fieldtype': 'Data',
		'fieldname': 'asset_name',
		'width': 170
	}, {
		'label': _('Serial Number'),
		'fieldtype': 'Link',
		'fieldname': 'serial_no',
		'width': 120,
		'options': 'Serial No'
	},{
		'label': _('Maintenance Team'),
		'fieldtype': 'Link',
		'fieldname': 'maintenance_team',
		'width': 140,
		'options': 'Asset Maintenance Team'
	},{
		'label': _('Maintenance Manager'),
		'fieldtype': 'Link',
		'fieldname': 'maintenance_manager',
		'width': 140,
		'options': 'User'
	},{
		'label': _('Task'),
		'fieldtype': 'Data',
		'fieldname': 'task',
		'width': 120
	},{
		'label': _('Type'),
		'fieldtype': 'Data',
		'fieldname': 'type',
		'width': 120
	},{
		'label': _('Status'),
		'fieldtype': 'Data',
		'fieldname': 'status',
		'width': 120
	},{
		'label': _('Periodicity'),
		'fieldtype': 'Data',
		'fieldname': 'periodicity',
		'width': 120
	},{
		'label': _('Assigned To'),
		'fieldtype': 'Link',
		'fieldname': 'assigned_to',
		'width': 120,
		'options': 'User'
	},{
		'label': _('Assigned To Name'),
		'fieldtype': 'Data',
		'fieldname': 'assigned_to_name',
		'width': 120
	},{
		'label': _('Start Date'),
		'fieldtype': 'Data',
		'fieldname': 'start_date',
		'width': 100
	},{
		'label': _('End Date'),
		'fieldtype': 'Data',
		'fieldname': 'end_date',
		'width': 100
	},{
		'label': _('Opening Meter'),
		'fieldtype': 'Data',
		'fieldname': 'opening_meter',
		'width': 140
	},{
		'label': _('Closing Meter'),
		'fieldtype': 'Data',
		'fieldname': 'closing_meter',
		'width': 140
	},{
		'label': _('Difference Meter'),
		'fieldtype': 'Data',
		'fieldname': 'diff_meter',
		'width': 140
	},{
		'label': _('Last Meter Reading'),
		'fieldtype': 'Data',
		'fieldname': 'last_meter_reading',
		'width': 140
	},{
		'label': _('Certificate Required'),
		'fieldtype': 'Data',
		'fieldname': 'certificate_required',
		'width': 120
	},{
		'label': _('Description'),
		'fieldtype': 'Data',
		'fieldname': 'description',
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

def get_tasks(asset_m):
	return daffy.db.sql("""
			select
				name, maintenance_task, maintenance_status, maintenance_type,
				periodicity, opening_meter, closing_meter, difference_meter,
				current_meter, assign_to, assign_to_name, start_date,
				end_date, description, certificate_required
			from
				`tabAsset Maintenance Task`
			where
				parent=%s order by creation desc
			""", (asset_m),as_dict=1)
	

def get_asset_maintenance_tasks(filters):
	data = []
	cond = build_condition(filters)
	asset_maintenance = daffy.db.sql("""
				select 
					name, item_name, maintenance_team,
					maintenance_manager_name, serial_no
				from 
					`tabAsset Maintenance`
				where
					{0} order by creation desc
				""".format(cond),as_dict=1)


	for asset_m in asset_maintenance:
		data.append({
			'asset_maintenance': asset_m.name,
			'asset_name': asset_m.item_name,
			'serial_no': asset_m.serial_no,
			'maintenance_team': asset_m.maintenance_team,
			'maintenance_manager': asset_m.maintenance_manager_name,
			'indent': 0,
			'has_value': True
			})

		tasks = get_tasks(asset_m.name)

		for item in tasks:
			data.append({
				"task": item.maintenance_task,
				"type": item.maintenance_type,
				"status": item.maintenance_status,
				"periodicity": item.periodicity,
				"assigned_to": item.assign_to,
				"assigned_to_name": item.assign_to_name,
				"start_date": item.start_date,
				"end_date": item.end_date,
				"opening_meter": item.opening_meter,
				"closing_meter": item.closing_meter,
				"diff_meter": item.difference_meter,
				"last_meter_reading": item.current_meter,
				"certificate_required": item.certificate_required,
				"description": item.description,
				'indent': 1,
				'has_value': True
				})

	return data



