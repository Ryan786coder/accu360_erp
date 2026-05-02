# -*- coding: utf-8 -*-
# Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest

class TestIssuePriority(unittest.TestCase):

	def test_priorities(self):
		make_priorities()
		priorities = daffy.get_list("Issue Priority")

		for priority in priorities:
			self.assertIn(priority.name, ["Low", "Medium", "High"])

def make_priorities():
	insert_priority("Low")
	insert_priority("Medium")
	insert_priority("High")

def insert_priority(name):
	if not daffy.db.exists("Issue Priority", name):
		daffy.get_doc({
			"doctype": "Issue Priority",
			"name": name
		}).insert(ignore_permissions=True)