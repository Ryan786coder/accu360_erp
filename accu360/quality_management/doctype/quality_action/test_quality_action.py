# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from accu360.quality_management.doctype.quality_procedure.test_quality_procedure import create_procedure
from accu360.quality_management.doctype.quality_goal.test_quality_goal import create_unit
from accu360.quality_management.doctype.quality_goal.test_quality_goal import create_goal
from accu360.quality_management.doctype.quality_review.test_quality_review import create_review

class TestQualityAction(unittest.TestCase):

	def test_quality_action(self):
		create_procedure()
		create_unit()
		create_goal()
		create_review()
		test_create_action = create_action()
		test_get_action = get_action()

		self.assertEquals(test_create_action, test_get_action)

def create_action():
	review = daffy.db.exists("Quality Review", {"goal": "GOAL-_Test Quality Goal"})
	action = daffy.get_doc({
		"doctype": "Quality Action",
		"action": "Corrective",
		"document_type": "Quality Review",
		"document_name": review,
		"date": daffy.utils.nowdate(),
		"goal": "GOAL-_Test Quality Goal",
		"procedure": "PRC-_Test Quality Procedure"
	})
	action_exist = daffy.db.exists("Quality Action", {"review": review})

	if not action_exist:
		action.insert()
		return action.name
	else:
		return action_exist

def get_action():
	review = daffy.db.exists("Quality Review", {"goal": "GOAL-_Test Quality Goal"})
	return daffy.db.exists("Quality Action", {"document_name": review})