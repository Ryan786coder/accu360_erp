# Copyright (c) 2017, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	""" delete doctypes """

	if daffy.db.exists("DocType", "Grading Structure"):
		daffy.delete_doc("DocType", "Grading Structure", force=1)

	if daffy.db.exists("DocType", "Grade Interval"):
		daffy.delete_doc("DocType", "Grade Interval", force=1)