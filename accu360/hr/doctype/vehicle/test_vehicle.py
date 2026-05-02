# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from daffy.utils import nowdate,flt, cstr,random_string
# test_records = daffy.get_test_records('Vehicle')

class TestVehicle(unittest.TestCase):
	def test_make_vehicle(self):
		vehicle = daffy.get_doc({
			"doctype": "Vehicle",
			"license_plate": random_string(10).upper(),
			"make": "Maruti",
			"model": "PCM",
			"last_odometer":5000,
			"acquisition_date":daffy.utils.nowdate(),
			"location": "Mumbai",
			"chassis_no": "1234ABCD",
			"uom": "Litre",
			"vehicle_value":daffy.utils.flt(500000)
		})
		vehicle.insert()
