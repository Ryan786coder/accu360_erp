# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class EmployeeIncentive(Document):
	def on_submit(self):
		company = daffy.db.get_value('Employee', self.employee, 'company')
		additional_salary = daffy.db.exists('Additional Salary', {
				'employee': self.employee, 
				'salary_component': self.salary_component,
				'payroll_date': self.payroll_date, 
				'company': company,
				'docstatus': 1
			})

		if not additional_salary:
			additional_salary = daffy.new_doc('Additional Salary')
			additional_salary.employee = self.employee
			additional_salary.salary_component = self.salary_component
			additional_salary.amount = self.incentive_amount
			additional_salary.payroll_date = self.payroll_date
			additional_salary.company = company
			additional_salary.submit()
			self.db_set('additional_salary', additional_salary.name)

		else:
			incentive_added = daffy.db.get_value('Additional Salary', additional_salary, 'amount') + self.incentive_amount
			daffy.db.set_value('Additional Salary', additional_salary, 'amount', incentive_added)
			self.db_set('additional_salary', additional_salary)

	def on_cancel(self):
		if self.additional_salary:
			incentive_removed = daffy.db.get_value('Additional Salary', self.additional_salary, 'amount') - self.incentive_amount
			if incentive_removed == 0:
				daffy.get_doc('Additional Salary', self.additional_salary).cancel()
			else:
				daffy.db.set_value('Additional Salary', self.additional_salary, 'amount', incentive_removed)

			self.db_set('additional_salary', '')

		
