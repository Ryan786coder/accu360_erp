# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from daffy.utils import nowdate
from accu360.hr.doctype.employee_onboarding.employee_onboarding import make_employee
from accu360.hr.doctype.employee_onboarding.employee_onboarding import IncompleteTaskError

class TestEmployeeOnboarding(unittest.TestCase):
	def test_employee_onboarding_incomplete_task(self):
		if daffy.db.exists('Employee Onboarding', {'employee_name': 'Test Researcher'}):
			daffy.delete_doc('Employee Onboarding', {'employee_name': 'Test Researcher'})
		_set_up()
		applicant = get_job_applicant()
		onboarding = daffy.new_doc('Employee Onboarding')
		onboarding.job_applicant = applicant.name
		onboarding.company = '_Test Company'
		onboarding.designation = 'Researcher'
		onboarding.append('activities', {
			'activity_name': 'Assign ID Card',
			'role': 'HR User',
			'required_for_employee_creation': 1
		})
		onboarding.append('activities', {
			'activity_name': 'Assign a laptop',
			'role': 'HR User'
		})
		onboarding.status = 'Pending'
		onboarding.insert()
		onboarding.submit()

		self.assertEqual(onboarding.project, 'Employee Onboarding : Test Researcher - test@researcher.com')

		# don't allow making employee if onboarding is not complete
		self.assertRaises(IncompleteTaskError, make_employee, onboarding.name)

		# complete the task
		project = daffy.get_doc('Project', onboarding.project)
		for task in daffy.get_all('Task', dict(project=project.name)):
			task = daffy.get_doc('Task', task.name)
			task.status = 'Completed'
			task.save()

		# make employee
		onboarding.reload()
		employee = make_employee(onboarding.name)
		employee.first_name = employee.employee_name
		employee.date_of_joining = nowdate()
		employee.date_of_birth = '1990-05-08'
		employee.gender = 'Female'
		employee.insert()
		self.assertEqual(employee.employee_name, 'Test Researcher')

def get_job_applicant():
	if daffy.db.exists('Job Applicant', 'Test Researcher - test@researcher.com'):
		return daffy.get_doc('Job Applicant', 'Test Researcher - test@researcher.com')
	applicant = daffy.new_doc('Job Applicant')
	applicant.applicant_name = 'Test Researcher'
	applicant.email_id = 'test@researcher.com'
	applicant.status = 'Open'
	applicant.cover_letter = 'I am a great Researcher.'
	applicant.insert()
	return applicant

def _set_up():
	for doctype in ["Employee Onboarding"]:
		daffy.db.sql("delete from `tab{doctype}`".format(doctype=doctype))

	project = "Employee Onboarding : Test Researcher - test@researcher.com"
	daffy.db.sql("delete from tabProject where name=%s", project)
	daffy.db.sql("delete from tabTask where project=%s", project)
