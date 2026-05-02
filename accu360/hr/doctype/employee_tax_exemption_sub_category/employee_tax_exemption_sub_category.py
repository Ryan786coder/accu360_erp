# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.utils import flt
from daffy.model.document import Document

class EmployeeTaxExemptionSubCategory(Document):
	def validate(self):
		category_max_amount = daffy.db.get_value("Employee Tax Exemption Category", self.exemption_category, "max_amount")
		if flt(self.max_amount) > flt(category_max_amount):
			daffy.throw(_("Max Exemption Amount cannot be greater than maximum exemption amount {0} of Tax Exemption Category {1}")
				.format(category_max_amount, self.exemption_category))