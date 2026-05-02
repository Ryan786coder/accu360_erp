# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.model.document import Document
from six import iteritems

class LeavePolicy(Document):
	def validate(self):
		if self.leave_policy_details:
			for lp_detail in self.leave_policy_details:
				max_leaves_allowed = daffy.db.get_value("Leave Type", lp_detail.leave_type, "max_leaves_allowed")
				if max_leaves_allowed > 0 and lp_detail.annual_allocation > max_leaves_allowed:
					daffy.throw(_("Maximum leave allowed in the leave type {0} is {1}").format(lp_detail.leave_type, max_leaves_allowed))

	def get_employees(self, args):
		conditions, values = [], []
		for field, value in iteritems(args):
			if value:
				conditions.append("{0}=%s".format(field))
				values.append(value)

		condition_str = " and " + " and ".join(conditions) if len(conditions) else ""

		employees = daffy._dict(daffy.db.sql("select name, date_of_joining from tabEmployee where status='Active' {condition}" #nosec
			.format(condition=condition_str), tuple(values)))

		return employees

	def assign_leave_policy(self, grade=None, department=None, designation=None, employee=None):
		employee_records = self.get_employees({
			"grade": grade,
			"department": department,
			"designation": designation,
			"name": employee
		})
		if employee_records:
			for employee in employee_records.keys():
				doc = daffy.get_doc("Employee", employee)
				doc.leave_policy = self.name
				doc.save()
			return 1
		else:
			daffy.msgprint(_("No Employee Found")) 

