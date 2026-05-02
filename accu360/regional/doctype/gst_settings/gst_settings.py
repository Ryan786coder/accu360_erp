# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy, os
from daffy import _
from daffy.utils import get_url, nowdate, date_diff
from daffy.model.document import Document
from daffy.contacts.doctype.contact.contact import get_default_contact

class EmailMissing(daffy.ValidationError): pass

class GSTSettings(Document):
	def onload(self):
		data = daffy._dict()
		data.total_addresses = daffy.db.sql('''select count(*) from tabAddress where country = "India"''')
		data.total_addresses_with_gstin = daffy.db.sql('''select distinct count(*)
			from tabAddress where country = "India" and ifnull(gstin, '')!='' ''')
		self.set_onload('data', data)

@daffy.whitelist()
def send_reminder():
	daffy.has_permission('GST Settings', throw=True)

	last_sent = daffy.db.get_single_value('GST Settings', 'gstin_email_sent_on')
	if last_sent and date_diff(nowdate(), last_sent) < 3:
		daffy.throw(_("Please wait 3 days before resending the reminder."))

	daffy.db.set_value('GST Settings', 'GST Settings', 'gstin_email_sent_on', nowdate())

	# enqueue if large number of customers, suppliser
	daffy.enqueue('accu360.regional.doctype.gst_settings.gst_settings.send_gstin_reminder_to_all_parties')
	daffy.msgprint(_('Email Reminders will be sent to all parties with email contacts'))

def send_gstin_reminder_to_all_parties():
	parties = []
	for address_name in daffy.db.sql('''select name
		from tabAddress where country = "India" and ifnull(gstin, '')='' '''):
		address = daffy.get_doc('Address', address_name[0])
		for link in address.links:
			party = daffy.get_doc(link.link_doctype, link.link_name)
			if link.link_doctype in ('Customer', 'Supplier'):
				t = (link.link_doctype, link.link_name, address.email_id)
				if not t in parties:
					parties.append(t)

	sent_to = []
	for party in parties:
		# get email from default contact
		try:
			email_id = _send_gstin_reminder(party[0], party[1], party[2], sent_to)
			sent_to.append(email_id)
		except EmailMissing:
			pass


@daffy.whitelist()
def send_gstin_reminder(party_type, party):
	'''Send GSTIN reminder to one party (called from Customer, Supplier form)'''
	daffy.has_permission(party_type, throw=True)
	email = _send_gstin_reminder(party_type ,party)
	if email:
		daffy.msgprint(_('Reminder to update GSTIN Sent'), title='Reminder sent', indicator='green')

def _send_gstin_reminder(party_type, party, default_email_id=None, sent_to=None):
	'''Send GST Reminder email'''
	email_id = daffy.db.get_value('Contact', get_default_contact(party_type, party), 'email_id')
	if not email_id:
		# get email from address
		email_id = default_email_id

	if not email_id:
		daffy.throw(_('Email not found in default contact'), exc=EmailMissing)

	if sent_to and email_id in sent_to:
		return

	daffy.sendmail(
		subject='Please update your GSTIN',
		recipients=email_id,
		message='''
		<p>Hello,</p>
		<p>Please help us send you GST Ready Invoices.</p>
		<p>
			<a href="{0}?party={1}">
			Click here to update your GSTIN Number in our system
			</a>
		</p>
		<p style="color: #aaa; font-size: 11px; margin-top: 30px;">
			Get your GST Ready ERP system at <a href="https://accu360.in">https://accu360.in</a>
			<br>
		</p>
		'''.format(os.path.join(get_url(), '/regional/india/update-gstin'), party)
	)

	return email_id
