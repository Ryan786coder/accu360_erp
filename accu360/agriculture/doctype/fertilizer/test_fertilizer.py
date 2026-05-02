# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest

class TestFertilizer(unittest.TestCase):
	def test_fertilizer_creation(self):
		self.assertEqual(daffy.db.exists('Fertilizer', 'Urea'), 'Urea')