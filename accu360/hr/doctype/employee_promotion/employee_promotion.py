# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.model.document import Document
from daffy.utils import getdate
from accu360.hr.utils import update_employee

class EmployeePromotion(Document):
	def validate(self):
		if daffy.get_value("Employee", self.employee, "status") == "Left":
			daffy.throw(_("Cannot promote Employee with status Left"))

	def before_submit(self):
		if getdate(self.promotion_date) > getdate():
			daffy.throw(_("Employee Promotion cannot be submitted before Promotion Date "),
				daffy.DocstatusTransitionError)

	def on_submit(self):
		employee = daffy.get_doc("Employee", self.employee)
		employee = update_employee(employee, self.promotion_details, date=self.promotion_date)
		employee.save()

	def on_cancel(self):
		employee = daffy.get_doc("Employee", self.employee)
		employee = update_employee(employee, self.promotion_details, cancel=True)
		employee.save()
