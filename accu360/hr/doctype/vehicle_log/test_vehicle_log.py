# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from daffy.utils import nowdate,flt, cstr,random_string
from accu360.hr.doctype.employee.test_employee import make_employee
from accu360.hr.doctype.vehicle_log.vehicle_log import make_expense_claim

class TestVehicleLog(unittest.TestCase):
	def setUp(self):
		employee_id = daffy.db.sql("""select name from `tabEmployee` where name='testdriver@example.com'""")
		self.employee_id = employee_id[0][0] if employee_id else None

		if not self.employee_id:
			self.employee_id = make_employee("testdriver@example.com", company="_Test Company")

		self.license_plate = get_vehicle(self.employee_id)
	
	def tearDown(self):
		daffy.delete_doc("Vehicle", self.license_plate, force=1)
		daffy.delete_doc("Employee", self.employee_id, force=1)

	def test_make_vehicle_log_and_syncing_of_odometer_value(self):
		vehicle_log = daffy.get_doc({
			"doctype": "Vehicle Log",
			"license_plate": cstr(self.license_plate),
			"employee": self.employee_id,
			"date":daffy.utils.nowdate(),
			"odometer":5010,
			"fuel_qty":daffy.utils.flt(50),
			"price": daffy.utils.flt(500)
		})
		vehicle_log.save()
		vehicle_log.submit()

		#checking value of vehicle odometer value on submit.
		vehicle = daffy.get_doc("Vehicle", self.license_plate)
		self.assertEqual(vehicle.last_odometer, vehicle_log.odometer)

		#checking value vehicle odometer on vehicle log cancellation.
		last_odometer = vehicle_log.last_odometer
		current_odometer = vehicle_log.odometer
		distance_travelled = current_odometer - last_odometer

		vehicle_log.cancel()
		vehicle.reload()

		self.assertEqual(vehicle.last_odometer, current_odometer - distance_travelled)

		vehicle_log.delete()
	
	def test_vehicle_log_fuel_expense(self):
		vehicle_log = daffy.get_doc({
			"doctype": "Vehicle Log",
			"license_plate": cstr(self.license_plate),
			"employee": self.employee_id,
			"date": daffy.utils.nowdate(),
			"odometer":5010,
			"fuel_qty":daffy.utils.flt(50),
			"price": daffy.utils.flt(500)
		})
		vehicle_log.save()
		vehicle_log.submit()

		expense_claim = make_expense_claim(vehicle_log.name)
		fuel_expense = expense_claim.expenses[0].amount
		self.assertEqual(fuel_expense, 50*500)

		vehicle_log.cancel()
		daffy.delete_doc("Expense Claim", expense_claim.name)
		daffy.delete_doc("Vehicle Log", vehicle_log.name)

def get_vehicle(employee_id):
	license_plate=random_string(10).upper()
	vehicle = daffy.get_doc({
			"doctype": "Vehicle",
			"license_plate": cstr(license_plate),
			"make": "Maruti",
			"model": "PCM",
			"employee": employee_id,
			"last_odometer":5000,
			"acquisition_date":daffy.utils.nowdate(),
			"location": "Mumbai",
			"chassis_no": "1234ABCD",
			"uom": "Litre",
			"vehicle_value":daffy.utils.flt(500000)
		})
	try:
		vehicle.insert()
	except daffy.DuplicateEntryError:
		pass
	return license_plate