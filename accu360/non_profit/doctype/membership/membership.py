# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.utils import add_days, add_years, nowdate, getdate
from daffy import _
import accu360


class Membership(Document):
	def validate(self):
		if not self.member or not daffy.db.exists("Member", self.member):
			member_name = daffy.get_value('Member', dict(email=daffy.session.user))

			if not member_name:
				user = daffy.get_doc('User', daffy.session.user)
				member = daffy.get_doc(dict(
					doctype='Member',
					email=daffy.session.user,
					membership_type=self.membership_type,
					member_name=user.get_fullname()
				)).insert(ignore_permissions=True)
				member_name = member.name

			if self.get("__islocal"):
				self.member = member_name

		# get last membership (if active)
		last_membership = accu360.get_last_membership()

		# if person applied for offline membership
		if last_membership and not daffy.session.user == "Administrator":
			# if last membership does not expire in 30 days, then do not allow to renew
			if getdate(add_days(last_membership.to_date, -30)) > getdate(nowdate()) :
				daffy.throw(_('You can only renew if your membership expires within 30 days'))

			self.from_date = add_days(last_membership.to_date, 1)
		elif daffy.session.user == "Administrator":
			self.from_date = self.from_date
		else:
			self.from_date = nowdate()

		self.to_date = add_years(self.from_date, 1)

	def on_payment_authorized(self, status_changed_to=None):
		if status_changed_to in ("Completed", "Authorized"):
			self.load_from_db()
			self.db_set('paid', 1)


