# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from accu360.quality_management.doctype.quality_review.test_quality_review import create_review

class TestQualityMeeting(unittest.TestCase):
	def test_quality_meeting(self):
		create_review()
		test_create_meeting = create_meeting()
		test_get_meeting = get_meeting()
		self.assertEquals(test_create_meeting, test_get_meeting)

def create_meeting():
	meeting = daffy.get_doc({
		"doctype": "Quality Meeting",
		"status": "Open",
		"date": daffy.utils.nowdate(),
		"agenda": [
			{
				"agenda": "Test Agenda"
			}
		],
		"minutes": [
			{
				"document_type": "Quality Review",
				"document_name": daffy.db.exists("Quality Review", {"goal": "GOAL-_Test Quality Goal"}),
				"minute": "Test Minute"
			}
		]
	})
	meeting_exist = daffy.db.exists("Quality Meeting", {"date": daffy.utils.nowdate(), "status": "Open"})

	if not meeting_exist:
		meeting.insert()
		return meeting.name
	else:
		return meeting_exist

def get_meeting():
	meeting = daffy.db.exists("Quality Meeting", {"date": daffy.utils.nowdate(), "status": "Open"})
	return meeting