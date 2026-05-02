# -*- coding: utf-8 -*-
# Copyright (c) 2021, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.utils import validate_email_add, get_datetime

class CallManagement(Document):
		

	def validate(self):
		if not self.email_id:
			daffy.throw("Email is Required !")
		elif not validate_email_add(self.email_id):
			daffy.throw("Email is Invalid !")
	
		if self.custom_status in ["Follow up", "Call Later", "Demo Required"]:
			if not self.follow_up_date:
				daffy.throw("Schedule Date is Required !")

	def add_calendar_event(self):
		status = daffy.db.sql("""select starts_on from `tabEvent`
				where reference_doc = %s""",(self.name), as_dict=1)
		for i in status:
			if i.starts_on == get_datetime(self.follow_up_date):
				daffy.msgprint("Event already exists !")
				return

		doc = daffy.new_doc('Event')
		doc.subject = self.custom_status,
		doc.organisation = self.organisation,
		doc.person = self.person,
		doc.starts_on = self.follow_up_date,
		doc.reference_doc = self.name
		doc.insert()
		daffy.msgprint("Event Created")

	
