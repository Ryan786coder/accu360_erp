# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class Weather(Document):
	def load_contents(self):
		docs = daffy.get_all("Agriculture Analysis Criteria", filters={'linked_doctype':'Weather'})
		for doc in docs:
			self.append('weather_parameter', {'title': str(doc.name)})
