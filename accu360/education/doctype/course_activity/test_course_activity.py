# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest

class TestCourseActivity(unittest.TestCase):
	pass

def make_course_activity(enrollment, content_type, content):
	activity = daffy.get_all("Course Activity", filters={'enrollment': enrollment, 'content_type': content_type, 'content': content})
	try:
		activity = daffy.get_doc("Course Activity", activity[0]['name'])
	except (IndexError, daffy.DoesNotExistError):
		activity = daffy.get_doc({
			"doctype": "Course Activity",
			"enrollment": enrollment,
			"content_type": content_type,
			"content": content,
			"activity_date": daffy.utils.datetime.datetime.now()
		}).insert()
	return activity
