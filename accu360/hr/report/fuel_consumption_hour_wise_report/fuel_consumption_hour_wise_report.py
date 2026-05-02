# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cstr, cint, getdate
from daffy import msgprint, _
from calendar import monthrange
from datetime import date, timedelta

def execute(filters=None):
	if not filters: filters = {}
	columns = get_columns()
	data = get_data(filters)

	return columns, data


def get_data(filters):
	data = []
	new_vehicle = 0
	sdate = daffy.utils.getdate(filters.get('from_date'))
	edate = daffy.utils.getdate(filters.get('to_date'))
	dates = [sdate+timedelta(days=x) for x in range((edate-sdate).days)]

	for k in dates:
		logs = get_vehicle_logs(k, filters)

		for vehicle in logs:
			trips = get_opening_(vehicle)
			data.append({
				"date": trips.get('date'),
				"vehicle_log": trips.get('name'),
				"opening_meter": trips.get('last_odometer'),
				"closing_meter": trips.get('odometer'),
				"uses_meter": trips.get('meter_diff'),
				"opening_fuel": trips.get('opening'),
				"fuel_issued": trips.get('issued'),
				"closing_fuel": trips.get('closing'),
				"consumed_hr": trips.get('consumed_per'),
				"fuel_used": trips.get('used'),
				"balance_fuel": trips.get('balance')
				})
				
	return data

def get_vehicle_logs(date, filters):	
	return daffy.db.sql("""select name, date, modified, last_odometer, odometer, odometer_difference, license_plate, consumed_per_hour
			from `tabVehicle Log` where date=%s and license_plate=%s and docstatus=1""",(date, filters.get('vehicle')), as_dict=1)

def get_opening_(vehicle):

	# ---------------- hack for changing mileage - don't touch ------------------------
	openings = daffy.db.sql("""select sum(sei.qty) as qty, vl.consumed_per_hour as cphr from `tabVehicle` v join `tabVehicle Log` vl
			on vl.license_plate=v.name join `tabStock Entry` se on se.vehicle_log=vl.name
			join `tabStock Entry Detail` sei on sei.parent= se.name where v.name = %s
			and se.modified < %s and se.docstatus=1 group by vl.consumed_per_hour order by vl.modified desc
			""", (vehicle.license_plate, vehicle.modified), as_dict=1)

	diffs = daffy.db.sql("""select sum(vl.odometer_difference) as diff, vl.consumed_per_hour as cphr from `tabVehicle` v
			join `tabVehicle Log` vl on vl.license_plate=v.name where v.name = %s
			and vl.modified < %s and vl.docstatus=1 group by vl.consumed_per_hour order by vl.modified desc
			""", (vehicle.license_plate, vehicle.modified), as_dict=1)

	last_opening = []
	extra_ = [k.cphr for k in openings]

	for j in diffs:
		for i in openings:
			if i.cphr == j.cphr:
				temp = i.qty - (j.diff * j.cphr)
				last_opening.append(temp)

	if len(openings) != len(diffs):
		for j in diffs:
			for i in openings:
				if j.cphr not in extra_:
					temp = 0 - (j.diff * j.cphr)
					last_opening.append(temp)
					break
	#-------------------------------------------------------------------------------------
	issued = daffy.db.sql('''select sum(sei.qty) as issued from `tabVehicle` v
		join `tabVehicle Log` vl on vl.license_plate=v.name join `tabStock Entry` se on
		se.vehicle_log=vl.name join `tabStock Entry Detail` sei on sei.parent= se.name
		where v.name = %s and vl.name = %s and se.docstatus=1''', (vehicle.license_plate, vehicle.name), as_dict=1)[0]

	opening_bal = 0.00
	issued_ = 0.00

	opening_bal = sum(last_opening)
	
	if issued.issued:
		issued_ = issued.issued

	used_ = vehicle.odometer_difference * vehicle.consumed_per_hour
	closing_ = (opening_bal+issued_)

	data = {
		"last_odometer": vehicle.last_odometer,
		"odometer": vehicle.odometer,
		"meter_diff": round(vehicle.odometer - vehicle.last_odometer, 2),
		"opening": round(opening_bal, 2),
		"issued": issued_,
		"closing": round(closing_, 2),
		"used": used_,
		"balance": round(closing_ - used_, 2),
		"date": vehicle.date,
		"name": vehicle.name,
		"consumed_per": vehicle.consumed_per_hour
		}

	return data


def get_columns():
	columns = [{
		'label': _('Date'),
		'fieldtype': 'Date',
		'fieldname': 'date',
		'width': 100
	}, {
		'label': _('Vehicle Log'),
		'fieldtype': 'Link',
		'fieldname': 'vehicle_log',
		'width': 200,
		'options': 'Vehicle Log'
	}, {
		'label': _('Opening Meter Reading'),
		'fieldtype': 'Float',
		'fieldname': 'opening_meter',
		'width': 100
	}, {
		'label': _('Closing Meter Reading'),
		'fieldtype': 'Float',
		'fieldname': 'closing_meter',
		'width': 100,
	}, {
		'label': _('Uses Meter Reading'),
		'fieldtype': 'Float',
		'fieldname': 'uses_meter',
		'width': 100,
	}, {
		'label': _('Opening Fuel'),
		'fieldtype': 'Float',
		'fieldname': 'opening_fuel',
		'width': 100,
	}, {
		'label': _('Fuel Issued'),
		'fieldtype': 'Float',
		'fieldname': 'fuel_issued',
		'width': 100,
	}, {
		'label': _('Closing Fuel'),
		'fieldtype': 'Float',
		'fieldname': 'closing_fuel',
		'width': 100,
	}, {
		'label': _('Consumed/HR'),
		'fieldtype': 'Float',
		'fieldname': 'consumed_hr',
		'width': 90,
	}, {
		'label': _('Used Fuel'),
		'fieldtype': 'Float',
		'fieldname': 'fuel_used',
		'width': 100,
	}, {
		'label': _('Balance Fuel'),
		'fieldtype': 'Float',
		'fieldname': 'balance_fuel',
		'width': 100,
	}, {
		'label': _('Carried Product'),
		'fieldtype': 'Data',
		'fieldname': 'carried_product',
		'width': 120,
	}, {
		'label': _('Worksite Location'),
		'fieldtype': 'Data',
		'fieldname': 'worksite_location',
		'width': 120,
	}]

	return columns
