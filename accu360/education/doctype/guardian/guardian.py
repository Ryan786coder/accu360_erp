# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.model.document import Document
from daffy.utils.csvutils import getlink

class Guardian(Document):
	def __setup__(self):
		self.onload()

	def onload(self):
		"""Load Students for quick view"""
		self.load_students()

	def load_students(self):
		"""Load `students` from the database"""
		self.students = []
		students = daffy.get_all("Student Guardian", filters={"guardian":self.name}, fields=["parent"])
		for student in students:
			self.append("students", {
				"student":student.parent,
				"student_name": daffy.db.get_value("Student", student.parent, "title")
			})

	def validate(self):
		self.students = []


@daffy.whitelist()
def invite_guardian(guardian):
	guardian_doc = daffy.get_doc("Guardian", guardian)
	if not guardian_doc.email_address:
		daffy.throw(_("Please set Email Address"))
	else:
		guardian_as_user = daffy.get_value('User', dict(email=guardian_doc.email_address))
		if guardian_as_user:
			daffy.msgprint(_("User {0} already exists").format(getlink("User", guardian_as_user)))
			return guardian_as_user
		else:
			user = daffy.get_doc({
				"doctype": "User",
				"first_name": guardian_doc.guardian_name,
				"email": guardian_doc.email_address,
				"user_type": "Website User",
				"send_welcome_email": 1
			}).insert(ignore_permissions = True)
			daffy.msgprint(_("User {0} created").format(getlink("User", user.name)))
			return user.name
