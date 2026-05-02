# -*- coding: utf-8 -*-
# Copyright (c) 2021, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class PartialBankEntry(Document):

	def make_payment_entry(self):
		sal_list = []
		for i in self.employees:
			if not i.hold:
				sal_list.append(i.salary_slip)

		doc = daffy.get_doc("Payroll Entry", self.payroll_entry)
		sal_list = {"sal_list": sal_list, "ref": self.name}
		doc.make_payment_entry(sal_list)


	def make_paid_status(self, call_type):
		for i in self.employees:
			
			sal_doc = daffy.get_doc("Salary Slip", i.salary_slip)
			if call_type=="Submit":
				sal_doc.db_set("payment_status", "Paid")
				if i.hold:
					sal_doc.db_set("payment_status", "On Hold")
					

			elif call_type=="Cancel":
				sal_doc.db_set("payment_status", "Unpaid")
				if i.hold:
					sal_doc.db_set("payment_status", "Unpaid")


@daffy.whitelist()
def get_emp_details(payroll, posting_date, start_date, end_date):
	if payroll:
		data = daffy.db.sql("""select sa.name, sa.employee, sa.employee_name, sa.department,
				sa.net_pay, sa.payment_status from `tabPayroll Entry` pe join `tabSalary Slip` sa on
				pe.name=sa.payroll_entry where sa.payroll_entry = %s and sa.docstatus=1 and sa.payment_status != 'Paid'
				and pe.docstatus=1""", (payroll), as_dict=1)

		if data:
			doc = create_doc(data, payroll, posting_date, start_date, end_date)
			return doc.as_dict()


def create_doc(data, payroll, posting_date, start_date, end_date):
	items = []
	for i in data:
		items.append({
			"employee": i.employee,
			"employee_name": i.employee_name,
			"department": i.department,
			"net_pay": i.net_pay,
			"hold": 1 if i.payment_status == "On Hold" else 0,
			"salary_slip": i.name,	
		})

	args = {
		"posting_date": posting_date,
		"start_date": start_date,
		"end_date": end_date,
		"payroll_entry": payroll,
		"employees": items	
		}
	pbe = daffy.new_doc("Partial Bank Entry")
	pbe = pbe.update(args)
	return pbe

