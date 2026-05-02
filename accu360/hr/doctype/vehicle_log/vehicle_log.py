# -*- coding: utf-8 -*-
# Copyright (c) 2015, daffy Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt, cstr
from daffy.model.mapper import get_mapped_doc
from daffy.model.document import Document

class VehicleLog(Document):
	def validate(self):
		self.validate_fuel_consumed_km_hr()

		last_odometer = daffy.db.get_value("Vehicle", self.license_plate, "last_odometer")

		if flt(self.odometer) < flt(last_odometer):
			daffy.throw(_("Current Odometer Value < Last Odometer Value {0}").format(self.last_odometer))


		if flt(self.odometer) and flt(self.last_odometer):
			self.odometer_difference = flt(self.odometer) - flt(self.last_odometer)

		docs = daffy.db.sql("""select name from `tabVehicle Log` where
				date > %s and license_plate = %s""", (self.date, self.license_plate), as_dict=1)
		for i in docs:
			if i.name:
				daffy.throw("Not permitted to create back-dated log !")


	def validate_fuel_consumed_km_hr(self):
		if self.consumption_type == "Hour":
			if not flt(self.consumed_per_hour) > 0.000:
				daffy.throw("Fuel Consumption is required !")

		if self.consumption_type == "Km":
			if not flt(self.consumed_per_km) > 0.000:
				daffy.throw("Fuel Consumption is required !")
			

	def on_submit(self):
		daffy.db.set_value("Vehicle", self.license_plate, "last_odometer", self.odometer)

	def on_cancel(self):
		if(self.last_odometer > 0):
			daffy.db.set_value("Vehicle", self.license_plate, "last_odometer", self.last_odometer)

		# Can't delete back-dated / previous entries 
		docs = daffy.db.sql("""select name from `tabVehicle Log` where
				creation > %s and license_plate = %s""", (self.creation, self.license_plate), as_dict=1)
		for i in docs:
			if i.name:
				daffy.throw("Not permitted to delete back-dated log !")

		docs = daffy.db.sql("""select name from `tabVehicle Log` where
				date > %s and license_plate = %s""", (self.date, self.license_plate), as_dict=1)
		for i in docs:
			if i.name:
				daffy.throw("Not permitted to delete back-dated log !")

@daffy.whitelist()
def make_expense_claim(docname):
	expense_claim = daffy.db.exists("Expense Claim", {"vehicle_log": docname})
	if expense_claim:
		daffy.throw(_("Expense Claim {0} already exists for the Vehicle Log").format(expense_claim))

	vehicle_log = daffy.get_doc("Vehicle Log", docname)
	service_expense = sum([flt(d.expense_amount) for d in vehicle_log.service_detail])

	claim_amount = service_expense + (flt(vehicle_log.price) * flt(vehicle_log.fuel_qty) or 1)
	if not claim_amount:
		daffy.throw(_("No additional expenses has been added"))

	exp_claim = daffy.new_doc("Expense Claim")
	exp_claim.employee = vehicle_log.employee
	exp_claim.vehicle_log = vehicle_log.name
	exp_claim.remark = _("Expense Claim for Vehicle Log {0}").format(vehicle_log.name)
	exp_claim.append("expenses", {
		"expense_date": vehicle_log.date,
		"description": _("Vehicle Expenses"),
		"amount": claim_amount
	})
	return exp_claim.as_dict()
