# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from accu360.quality_management.doctype.quality_procedure.test_quality_procedure import create_procedure

class TestQualityGoal(unittest.TestCase):

	def test_quality_goal(self):
		create_procedure()
		create_unit()
		test_create_goal = create_goal()
		test_get_goal = get_goal()

		self.assertEquals(test_create_goal, test_get_goal)

def create_goal():
	goal = daffy.get_doc({
		"doctype": "Quality Goal",
		"goal": "_Test Quality Goal",
		"procedure": "PRC-_Test Quality Procedure",
		"objectives": [
			{
				"objective": "_Test Quality Objective",
				"target": "4",
				"uom": "_Test UOM"
			}
		]
	})
	goal_exist = daffy.db.exists("Quality Goal", {"goal": goal.goal})
	if not goal_exist:
		goal.insert()
		return goal.name
	else:
		return goal_exist

def get_goal():
	goal = daffy.db.exists("Quality Goal", "GOAL-_Test Quality Goal")
	return goal

def create_unit():
	unit = daffy.get_doc({
		"doctype": "UOM",
		"uom_name": "_Test UOM",
	})
	unit_exist = daffy.db.exists("UOM", unit.uom_name)
	if not unit_exist:
		unit.insert()
