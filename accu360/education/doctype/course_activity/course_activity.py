# -*- coding: utf-8 -*-
# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.model.document import Document

class CourseActivity(Document):
	def validate(self):
		self.check_if_enrolled()


	def check_if_enrolled(self):
		if daffy.db.exists("Course Enrollment", self.enrollment):
			return True
		else:
			daffy.throw(_("Course Enrollment {0} does not exists".format(self.enrollment)))