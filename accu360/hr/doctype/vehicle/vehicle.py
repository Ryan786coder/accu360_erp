# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import getdate
from daffy.model.document import Document
from daffy.utils import flt

class Vehicle(Document):
	def validate(self):
		if getdate(self.start_date) > getdate(self.end_date):
			daffy.throw(_("Insurance Start date should be less than Insurance End date"))
		if getdate(self.carbon_check_date) > getdate():
			daffy.throw(_("Last carbon check date cannot be a future date"))

		if self.consumption_type == "Hour":
			if not flt(self.consumed_per_hour) > 0.000:
				daffy.throw("Fuel Consumption is required !")

		if self.consumption_type == "Km":
			if not flt(self.consumed_per_km) > 0.000:
				daffy.throw("Fuel Consumption is required !")
