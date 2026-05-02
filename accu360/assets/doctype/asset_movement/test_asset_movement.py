# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
import accu360
from accu360.stock.doctype.item.test_item import make_item
from daffy.utils import now, nowdate, get_last_day, add_days
from accu360.assets.doctype.asset.test_asset import create_asset_data
from accu360.stock.doctype.serial_no.serial_no import get_serial_nos
from accu360.hr.doctype.employee.test_employee import make_employee
from accu360.stock.doctype.purchase_receipt.test_purchase_receipt import make_purchase_receipt

class TestAssetMovement(unittest.TestCase):
	def setUp(self):
		create_asset_data()
		make_location()

	def test_movement(self):
		pr = make_purchase_receipt(item_code="Macbook Pro",
			qty=1, rate=100000.0, location="Test Location")

		asset_name = daffy.db.get_value("Asset", {"purchase_receipt": pr.name}, 'name')
		asset = daffy.get_doc('Asset', asset_name)
		asset.calculate_depreciation = 1
		asset.available_for_use_date = '2020-06-06'
		asset.purchase_date = '2020-06-06'
		asset.append("finance_books", {
			"expected_value_after_useful_life": 10000,
			"next_depreciation_date": "2020-12-31",
			"depreciation_method": "Straight Line",
			"total_number_of_depreciations": 3,
			"frequency_of_depreciation": 10
		})

		if asset.docstatus == 0:
			asset.submit()

		# check asset movement is created
		if not daffy.db.exists("Location", "Test Location 2"):
			daffy.get_doc({
				'doctype': 'Location',
				'location_name': 'Test Location 2'
			}).insert()

		movement1 = create_asset_movement(purpose = 'Transfer', company = asset.company, 
			assets = [{ 'asset': asset.name , 'source_location': 'Test Location', 'target_location': 'Test Location 2'}],
			reference_doctype = 'Purchase Receipt', reference_name = pr.name)
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), "Test Location 2")

		movement2 = create_asset_movement(purpose = 'Transfer', company = asset.company, 
			assets = [{ 'asset': asset.name , 'source_location': 'Test Location 2', 'target_location': 'Test Location'}],
			reference_doctype = 'Purchase Receipt', reference_name = pr.name)
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), "Test Location")

		movement1.cancel()
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), "Test Location")

		employee = make_employee("testassetmovemp@example.com", company="_Test Company")
		movement3 = create_asset_movement(purpose = 'Issue', company = asset.company, 
			assets = [{ 'asset': asset.name , 'source_location': 'Test Location', 'to_employee': employee}],
			reference_doctype = 'Purchase Receipt', reference_name = pr.name)
		
		# after issuing asset should belong to an employee not at a location
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), None)
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "custodian"), employee)
	
	def test_last_movement_cancellation(self):
		pr = make_purchase_receipt(item_code="Macbook Pro",
			qty=1, rate=100000.0, location="Test Location")
		
		asset_name = daffy.db.get_value("Asset", {"purchase_receipt": pr.name}, 'name')
		asset = daffy.get_doc('Asset', asset_name)
		asset.calculate_depreciation = 1
		asset.available_for_use_date = '2020-06-06'
		asset.purchase_date = '2020-06-06'
		asset.append("finance_books", {
			"expected_value_after_useful_life": 10000,
			"next_depreciation_date": "2020-12-31",
			"depreciation_method": "Straight Line",
			"total_number_of_depreciations": 3,
			"frequency_of_depreciation": 10
		})
		if asset.docstatus == 0:
			asset.submit()
		
		if not daffy.db.exists("Location", "Test Location 2"):
			daffy.get_doc({
				'doctype': 'Location',
				'location_name': 'Test Location 2'
			}).insert()
		
		movement = daffy.get_doc({'doctype': 'Asset Movement', 'reference_name': pr.name })
		self.assertRaises(daffy.ValidationError, movement.cancel)

		movement1 = create_asset_movement(purpose = 'Transfer', company = asset.company, 
			assets = [{ 'asset': asset.name , 'source_location': 'Test Location', 'target_location': 'Test Location 2'}],
			reference_doctype = 'Purchase Receipt', reference_name = pr.name)
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), "Test Location 2")

		movement1.cancel()
		self.assertEqual(daffy.db.get_value("Asset", asset.name, "location"), "Test Location")

def create_asset_movement(**args):
	args = daffy._dict(args)

	if not args.transaction_date:
		args.transaction_date = now()

	movement = daffy.new_doc("Asset Movement")
	movement.update({
		"assets": args.assets,
		"transaction_date": args.transaction_date,
		"company": args.company,
		'purpose': args.purpose or 'Receipt',
		'reference_doctype': args.reference_doctype,
		'reference_name': args.reference_name
	})

	movement.insert()
	movement.submit()

	return movement

def make_location():
	for location in ['Pune', 'Mumbai', 'Nagpur']:
		if not daffy.db.exists('Location', location):
			daffy.get_doc({
				'doctype': 'Location',
				'location_name': location
			}).insert(ignore_permissions = True)
