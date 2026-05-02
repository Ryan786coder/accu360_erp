# -*- coding: utf-8 -*-
# Copyright (c) 2021, NanoInformatics and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from datetime import datetime

class BulkLeaveWithoutPay(Document):

	def validate(self):
		cond = self.get_filter_condition()
		emps = daffy.db.sql("select employee, employee_name from `tabEmployee` where {0} and status='Active'".format(cond), as_dict=1)

		self.emp_list = []
		for i in emps:
			row = self.append('emp_list', {})
			row.emp = i.employee
			row.emp_name = i.employee_name

	def on_submit(self):
		emp_list = []
		for i in self.emp_list:
			emp_list.append(i.emp)

		att_data = daffy.db.sql("""select employee, attendance_date from `tabAttendance`
				where status='Absent' and employee in %s
				and attendance_date between %s and %s and docstatus!=2
				""",(emp_list, self.start_date, self.end_date), as_dict=1)
		
		daffy.db.sql("""delete from `tabAttendance`
				where status='Absent' and employee in %s
				and attendance_date between %s and %s
				""",(emp_list, self.start_date, self.end_date))

		for i in att_data:
			try:
				leave_approver = daffy.db.sql("""select approver from `tabDepartment Approver`
								where parentfield='leave_approvers' and
								parent=(select department from `tabEmployee` where
								employee=%s) limit 1;""", (i.employee),as_dict=1)
				args = {
					"employee": i.employee,
					"leave_type": "Leave Without Pay",
					"from_date": i.attendance_date,
					"to_date": i.attendance_date,
					"leave_approver": leave_approver[0].approver,
					"description": "Absent - Bulk Leave Without Pay",
					"status": "Approved",
					"follow_via_email": 0,
					"posting_date": str(datetime.today().strftime('%Y-%m-%d'))
					}
				la = daffy.new_doc("Leave Application")
				la = la.update(args)
				la.save()
			except Exception as e:
				daffy.msgprint(e)
				continue

		for i in att_data:
			try:
				doc_name = daffy.db.sql("""select name from `tabLeave Application`
						where from_date = %s and to_date = %s and employee = %s
						""", (i.attendance_date, i.attendance_date, i.employee), as_dict=1)

				daffy.db.sql("""update `tabLeave Application`
						set workflow_state='Approved'
						where from_date = %s and to_date = %s and employee = %s
						""", (i.attendance_date, i.attendance_date, i.employee))

				doc = daffy.get_doc("Leave Application", doc_name[0].name)
				doc.submit()

			except Exception as e:
				daffy.msgprint(e)
				continue

		daffy.msgprint(
    			msg='Leave Applications Submitted For {0} Days'.format(len(att_data)),
    			title='Successfull',
    			indicator="green"
			)
	

	def get_filter_condition(self):
		cond = ''
		for f in ['company', 'branch', 'department', 'designation']:
			if self.get(f):
				cond += " and " + f + " = '" + self.get(f).replace("'", "\'") + "'"
		cond = cond.replace(" and ","", 1)
		return cond
