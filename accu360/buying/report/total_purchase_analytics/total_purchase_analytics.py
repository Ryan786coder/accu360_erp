# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
from accu360.selling.report.total_sales_analytics.total_sales_analytics import Analytics

def execute(filters=None):
	return Analytics(filters).run()