# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from accu360.projects.report.billing_summary import get_columns, get_data

def execute(filters=None):
	filters = daffy._dict(filters or {})
	columns = get_columns()

	data = get_data(filters)
	return columns, data