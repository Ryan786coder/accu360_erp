# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# MIT License. See license.txt

from __future__ import unicode_literals
import daffy
import unittest

from daffy.desk import notifications
from daffy.test_runner import make_test_objects

class TestNotifications(unittest.TestCase):
	def test_get_notifications_for_targets(self):
		'''
			Test notification config entries for targets as percentages
		'''

		company = daffy.get_all("Company")[0]
		daffy.db.set_value("Company", company.name, "monthly_sales_target", 10000)
		daffy.db.set_value("Company", company.name, "total_monthly_sales", 1000)

		config = notifications.get_notification_config()
		doc_target_percents = notifications.get_notifications_for_targets(config, {})

		self.assertEqual(doc_target_percents['Company'][company.name], 10)

		daffy.db.set_value("Company", company.name, "monthly_sales_target", 2000)
		daffy.db.set_value("Company", company.name, "total_monthly_sales", 0)

		config = notifications.get_notification_config()
		doc_target_percents = notifications.get_notifications_for_targets(config, {})

		self.assertEqual(doc_target_percents['Company'][company.name], 0)
