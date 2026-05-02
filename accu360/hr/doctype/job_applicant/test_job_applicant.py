# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest

# test_records = daffy.get_test_records('Job Applicant')

class TestJobApplicant(unittest.TestCase):
	pass

def create_job_applicant(**args):
	args = daffy._dict(args)
	job_applicant = daffy.get_doc({
		"doctype": "Job Applicant",
		"applicant_name": args.applicant_name or "_Test Applicant",
		"email_id": args.email_id or "test_applicant@example.com",
		"status": args.status or "Open"
	})
	job_applicant.save()
	return job_applicant