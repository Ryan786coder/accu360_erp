# Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
import functools
import re
from daffy.utils import (cstr, validate_email_address, cint, comma_and, has_gravatar, now, getdate, nowdate)
from daffy.model.mapper import get_mapped_doc

from accu360.controllers.selling_controller import SellingController
from daffy.contacts.address_and_contact import load_address_and_contact
from accu360.accounts.party import set_taxes
from daffy.email.inbox import link_communication_to_document
import json
from daffy.utils import add_days, add_months, add_to_date, get_datetime
from operator import itemgetter

sender_field = "email_id"

class Lead(SellingController):
	def get_feed(self):
		return '{0}: {1}'.format(_(self.status), self.lead_name)

	def onload(self):
		customer = daffy.db.get_value("Customer", {"lead_name": self.name})
		self.get("__onload").is_customer = customer
		load_address_and_contact(self)

	def on_change(doc):
		daffy.call("accu360.utilities.push_notification.lead_update.send_notification", doc=doc)	
		

	def validate(self):
		self.set_lead_name()
		self._prev = daffy._dict({
			"contact_date": daffy.db.get_value("Lead", self.name, "contact_date") if \
				(not cint(self.get("__islocal"))) else None,
			"ends_on": daffy.db.get_value("Lead", self.name, "ends_on") if \
				(not cint(self.get("__islocal"))) else None,
			"contact_by": daffy.db.get_value("Lead", self.name, "contact_by") if \
				(not cint(self.get("__islocal"))) else None,
		})

		self.set_status()
		self.check_email_id_is_unique()

		if self.email_id:
			if not self.flags.ignore_email_validation:
				validate_email_address(self.email_id, True)

			if self.email_id == self.lead_owner:
				daffy.throw(_("Lead Owner cannot be same as the Lead"))

			if self.email_id == self.contact_by:
				daffy.throw(_("Next Contact By cannot be same as the Lead Email Address"))

			if self.is_new() or not self.image:
				self.image = has_gravatar(self.email_id)

		if self.contact_date and getdate(self.contact_date) < getdate(nowdate()):
			daffy.throw(_("Next Contact Date cannot be in the past"))

		if (self.ends_on and self.contact_date and
			(getdate(self.ends_on) < getdate(self.contact_date))):
			daffy.throw(_("Ends On date cannot be before Next Contact Date."))

	def on_update(self):
		self.add_calendar_event()


	def add_calendar_event(self, opts=None, force=False):
		super(Lead, self).add_calendar_event({
			"owner": self.lead_owner,
			"starts_on": self.contact_date,
			"ends_on": self.ends_on or "",
			"subject": ('Contact ' + cstr(self.lead_name)),
			"description": ('Contact ' + cstr(self.lead_name)) + \
				(self.contact_by and ('. By : ' + cstr(self.contact_by)) or '')
		}, force)

	def check_email_id_is_unique(self):
		if self.email_id:
			# validate email is unique
			duplicate_leads = daffy.db.sql_list("""select name from tabLead
				where email_id=%s and name!=%s""", (self.email_id, self.name))

			if duplicate_leads:
				daffy.throw(_("Email Address must be unique, already exists for {0}")
					.format(comma_and(duplicate_leads)), daffy.DuplicateEntryError)

	def on_trash(self):
		daffy.db.sql("""update `tabIssue` set lead='' where lead=%s""",
			self.name)

		self.delete_events()

	def has_customer(self):
		return daffy.db.get_value("Customer", {"lead_name": self.name})

	def has_opportunity(self):
		return daffy.db.get_value("Opportunity", {"party_name": self.name, "status": ["!=", "Lost"]})

	def has_quotation(self):
		return daffy.db.get_value("Quotation", {
			"party_name": self.name,
			"docstatus": 1,
			"status": ["!=", "Lost"]

		})

	def has_lost_quotation(self):
		return daffy.db.get_value("Quotation", {
			"party_name": self.name,
			"docstatus": 1,
			"status": "Lost"
		})

	def set_lead_name(self):
		if not self.lead_name:
			# Check for leads being created through data import
			if not self.company_name and not self.flags.ignore_mandatory:
				daffy.throw(_("A Lead requires either a person's name or an organization's name"))

			self.lead_name = self.company_name

@daffy.whitelist()
def make_customer(source_name, target_doc=None):
	return _make_customer(source_name, target_doc)

def _make_customer(source_name, target_doc=None, ignore_permissions=False):
	def set_missing_values(source, target):
		if source.company_name:
			target.customer_type = "Company"
			target.customer_name = source.company_name
		else:
			target.customer_type = "Individual"
			target.customer_name = source.lead_name

		target.customer_group = daffy.db.get_default("Customer Group")

	doclist = get_mapped_doc("Lead", source_name,
		{"Lead": {
			"doctype": "Customer",
			"field_map": {
				"name": "lead_name",
				"company_name": "customer_name",
				"contact_no": "phone_1",
				"fax": "fax_1"
			}
		}}, target_doc, set_missing_values, ignore_permissions=ignore_permissions)

	return doclist

@daffy.whitelist()
def make_opportunity(source_name, target_doc=None):
	def set_missing_values(source, target):
		_set_missing_values(source, target)

	target_doc = get_mapped_doc("Lead", source_name,
		{"Lead": {
			"doctype": "Opportunity",
			"field_map": {
				"campaign_name": "campaign",
				"doctype": "opportunity_from",
				"name": "party_name",
				"lead_name": "contact_display",
				"company_name": "customer_name",
				"email_id": "contact_email",
				"mobile_no": "contact_mobile"
			}
		}}, target_doc, set_missing_values)

	return target_doc

@daffy.whitelist()
def make_quotation(source_name, target_doc=None):
	def set_missing_values(source, target):
		_set_missing_values(source, target)

	target_doc = get_mapped_doc("Lead", source_name,
		{"Lead": {
			"doctype": "Quotation",
			"field_map": {
				"name": "party_name"
			}
		}}, target_doc, set_missing_values)

	target_doc.quotation_to = "Lead"
	target_doc.run_method("set_missing_values")
	target_doc.run_method("set_other_charges")
	target_doc.run_method("calculate_taxes_and_totals")

	return target_doc

def _set_missing_values(source, target):
	address = daffy.get_all('Dynamic Link', {
			'link_doctype': source.doctype,
			'link_name': source.name,
			'parenttype': 'Address',
		}, ['parent'], limit=1)

	contact = daffy.get_all('Dynamic Link', {
			'link_doctype': source.doctype,
			'link_name': source.name,
			'parenttype': 'Contact',
		}, ['parent'], limit=1)

	if address:
		target.customer_address = address[0].parent

	if contact:
		target.contact_person = contact[0].parent

@daffy.whitelist()
def get_lead_details(lead, posting_date=None, company=None):
	if not lead: return {}

	from accu360.accounts.party import set_address_details
	out = daffy._dict()

	lead_doc = daffy.get_doc("Lead", lead)
	lead = lead_doc

	out.update({
		"territory": lead.territory,
		"customer_name": lead.company_name or lead.lead_name,
		"contact_display": " ".join(filter(None, [lead.salutation, lead.lead_name])),
		"contact_email": lead.email_id,
		"contact_mobile": lead.mobile_no,
		"contact_phone": lead.phone,
	})

	set_address_details(out, lead, "Lead")

	taxes_and_charges = set_taxes(None, 'Lead', posting_date, company,
		billing_address=out.get('customer_address'), shipping_address=out.get('shipping_address_name'))
	if taxes_and_charges:
		out['taxes_and_charges'] = taxes_and_charges

	return out

@daffy.whitelist()
def make_lead_from_communication(communication, ignore_communication_links=False):
	""" raise a issue from email """

	doc = daffy.get_doc("Communication", communication)
	lead_name = None
	if doc.sender:
		lead_name = daffy.db.get_value("Lead", {"email_id": doc.sender})
	if not lead_name and doc.phone_no:
		lead_name = daffy.db.get_value("Lead", {"mobile_no": doc.phone_no})
	if not lead_name:
		lead = daffy.get_doc({
			"doctype": "Lead",
			"lead_name": doc.sender_full_name,
			"email_id": doc.sender,
			"mobile_no": doc.phone_no
		})
		lead.flags.ignore_mandatory = True
		lead.flags.ignore_permissions = True
		lead.insert()

		lead_name = lead.name

	link_communication_to_document(doc, "Lead", lead_name, ignore_communication_links)
	return lead_name

def get_lead_with_phone_number(number):
	if not number: return

	leads = daffy.get_all('Lead', or_filters={
		'phone': ['like', '%{}'.format(number)],
		'mobile_no': ['like', '%{}'.format(number)]
	}, limit=1)

	lead = leads[0].name if leads else None

	return lead

#======================================= CRM WORKSPACE =========================================================
@daffy.whitelist()
def get_lead_field_fill_ratio(lead):
	fields = daffy.db.sql("""select * from `tabLead` where name=%s""", (lead), as_dict=1)[0]
	total = len(fields)
	filled = 0
	
	for key in fields:
		if fields[key] != None:
			filled+=1

	return round((filled*100/total), 2)

@daffy.whitelist()
def get_opportunity_amount_prob(lead):
	# --- Sum of all opportunity & average of all probability ---
	opportunity = daffy.db.sql("""select
				sum(opportunity_amount) as opportunity_amount,
				sum(probability)/count(name) as probability
				from `tabOpportunity` where party_name=%s""", (lead), as_dict=1)[0]

	return {"amount": opportunity.opportunity_amount if opportunity.opportunity_amount else 0,
		"probability": opportunity.probability if opportunity.probability else 0
		}

#------------------ Lead Quick Edit ------------------------
@daffy.whitelist()
def get_lead_quick_edit_fields(lead):
	meta = daffy.get_meta('Lead')
	for field in meta.fields:
		if field.fieldname == "status":
			return {"options": field.options}

@daffy.whitelist()
def set_lead_quick_edit_fields(lead, values):
	values = json.loads(values)
	doc = daffy.get_doc("Lead", lead)
	if values.get('status'):
		doc.status = values.get('status')
	if values.get('contact_date'):
		doc.contact_date = values.get('contact_date')
	if values.get('ends_on'):
		doc.ends_on = values.get('ends_on')
	if values.get('contact_date') and not values.get('ends_on'):
		doc.ends_on = add_to_date(get_datetime(values.get('contact_date')), hours=1)
	doc.save()
#===========================================================
#------------------ Create Event ref Lead  ------------------------
@daffy.whitelist()
def get_lead_create_event(lead):
	table_fields = []
	
	meta = daffy.get_meta('Event')
	for field in meta.fields:
		if field.allow_in_quick_entry or field.reqd==1:
			table_fields.append({
					"label": field.label,
					"fieldname": field.fieldname,
					"fieldtype": field.fieldtype,
					"options": field.options,
					"reqd": field.reqd,
					"depends_on": field.depends_on
					})

	return {"table_fields": table_fields}

@daffy.whitelist()
def set_lead_create_event(lead, values):
	values = json.loads(values)
	args = {
		"doctype": "Event",
		"title": 'New Event 1',
		}
	for field in values:
		args[field] = values.get(field)
	
	if not values.get("ends_on"):
		args['ends_on'] = add_to_date(get_datetime(values.get('starts_on')), hours=1)

	args['event_participants'] =  [{
				'reference_doctype': 'Lead',
				'reference_docname': lead
				}]

	ev = daffy.get_doc(args)
	ev.save()

#------------------ CRM Create Lead  ------------------------
@daffy.whitelist()
def crm_create_lead():
	table_fields = []
	
	meta = daffy.get_meta('Lead')
	for field in meta.fields:
		if field.fieldtype not in ["Tab Break", "Table"]:
			table_fields.append({
				"label": field.label,
				"fieldname": field.fieldname,
				"fieldtype": field.fieldtype,
				"options": field.options,
				"reqd": field.reqd,
				"depends_on": field.depends_on
			})

	return {"table_fields": table_fields}

@daffy.whitelist()
def crm_save_lead(values):
	values = json.loads(values)
	args = {
		"doctype": "Lead",
		"title": 'New Lead 1',
		}
	for field in values:
		args[field] = values.get(field)

	ld = daffy.get_doc(args)
	ld.save()

#------------------ CRM Create Event  ------------------------
@daffy.whitelist()
def crm_create_event():
	table_fields = []
	
	meta = daffy.get_meta('Event')
	for field in meta.fields:
		if field.fieldtype != "Tab Break" and field.fieldtype != "Table":
			table_fields.append({
				"label": field.label,
				"fieldname": field.fieldname,
				"fieldtype": field.fieldtype,
				"options": field.options,
				"reqd": field.reqd,
				"depends_on": field.depends_on
			})

	return {"table_fields": table_fields}

@daffy.whitelist()
def crm_save_event(values):
	values = json.loads(values)
	args = {
		"doctype": "Event",
		"title": 'New Event 1',
		}
	for field in values:
		args[field] = values.get(field)

	ld = daffy.get_doc(args)
	ld.save()

#------------------ CRM Edit Event  ------------------------
@daffy.whitelist()
def edit_event_doc(event):
	table_fields = []

	meta = daffy.get_meta('Event')
	for field in meta.fields:
		if field.fieldtype != "Tab Break" and field.fieldtype != "Table":
			table_fields.append({
				"label": field.label,
				"fieldname": field.fieldname,
				"fieldtype": field.fieldtype,
				"options": field.options,
				"reqd": field.reqd,
				"depends_on": field.depends_on
			})

	doc = daffy.get_doc("Event", event)
	for i in table_fields:		
		if doc.get(i.get('fieldname')):
			i['default'] = doc.get(i.get('fieldname'))

	return {"table_fields": table_fields}

@daffy.whitelist()
def edit_save_event_doc(event, values):
	values = json.loads(values)
	doc = daffy.get_doc("Event", event)
	for field in values:
		setattr(doc, field, values.get(field))
	doc.save()


#===========================================================


@daffy.whitelist()
def get_leads_for_workspace():
	return daffy.db.get_list('Lead',  fields=['name', 'lead_name', 'image'])

@daffy.whitelist()
def get_events_for_workspace():
	return daffy.db.get_list('Event',  fields=['subject', 'starts_on', 'status', 'name'], filters={'status': ['!=', 'Closed']})


@daffy.whitelist()
def get_lead_fields(lead):
	if not lead:
		daffy.throw("Lead is required to render fields.")

	# ------------- Get Fields ------------------
	doc = daffy.get_doc("Lead", lead)
	meta = daffy.get_meta('Lead')

	
	fields = []
	for field in meta.fields:
		if field.allow_in_quick_entry:
			fields.append({"field_name": field.fieldname, "label": field.label, "value": doc.get(field.fieldname), "fieldtype": field.fieldtype})

	events = daffy.db.sql("""select
			e.name, e.subject, e.status, e.starts_on, e.ends_on, e.color
				from `tabEvent` e join `tabEvent Participants` ep on
			ep.parent=e.name where ep.reference_docname=%s order by e.modified desc""", (lead), as_dict=1)

	todos = daffy.db.sql("""select
			name, status, priority, date, owner, color, description
				from `tabToDo`
			where reference_name=%s order by date desc""", (lead), as_dict=1)

	comments = daffy.db.sql("""select
			creation, reference_name, comment_type, content, owner
				from `tabComment`
			where reference_name=%s order by creation desc""", (lead), as_dict=1)

	comments_communi = daffy.db.sql("""select
			owner, creation, reference_name, content, sent_or_received
				from `tabCommunication`
			where reference_name=%s order by creation desc""", (lead), as_dict=1)

	comments = comments + comments_communi
	comments = sorted(comments, key=itemgetter('creation'), reverse=True) 

	contact_list, address_list = load_address_and_contact_(lead, key=None)


	return {
		"doc": doc, 
		"fields": fields, 
		"events": events, 
		"todos": todos, 
		"comments": comments,
		"comments_communi": comments_communi, 
		"contact_list": contact_list, 
		"address_list": address_list
		}




def load_address_and_contact_(lead, key=None):
	"""Loads address list and contact list in `__onload`"""
	from daffy.contacts.doctype.address.address import get_address_display, get_condensed_address

	filters = [
		["Dynamic Link", "link_doctype", "=", "Lead"],
		["Dynamic Link", "link_name", "=", lead],
		["Dynamic Link", "parenttype", "=", "Address"],
	]
	address_list = daffy.get_all("Address", filters=filters, fields=["*"])

	address_list = [a.update({"display": get_address_display(a)})
		for a in address_list]

	address_list = sorted(address_list,
		key = functools.cmp_to_key(lambda a, b:
			(int(a.is_primary_address - b.is_primary_address)) or
			(1 if a.modified - b.modified else 0)), reverse=True)

	contact_list = []
	filters = [
		["Dynamic Link", "link_doctype", "=", "Lead"],
		["Dynamic Link", "link_name", "=", lead],
		["Dynamic Link", "parenttype", "=", "Contact"],
	]
	contact_list = daffy.get_all("Contact", filters=filters, fields=["*"])

	for contact in contact_list:
		contact["email_ids"] = daffy.get_list("Contact Email", filters={
				"parenttype": "Contact",
				"parent": contact.name,
				"is_primary": 0
			}, fields=["email_id"])

		contact["phone_nos"] = daffy.get_list("Contact Phone", filters={
				"parenttype": "Contact",
				"parent": contact.name,
				"is_primary_phone": 0,
				"is_primary_mobile_no": 0
			}, fields=["phone"])

		if contact.address:
			address = daffy.get_doc("Address", contact.address)
			contact["address"] = get_condensed_address(address)

	contact_list = sorted(contact_list,
		key = functools.cmp_to_key(lambda a, b:
			(int(a.is_primary_contact - b.is_primary_contact)) or
			(1 if a.modified - b.modified else 0)), reverse=True)

	contact_list_ = []
	address_list_ = []

	for add in address_list:
		address_list_.append(add.display)

	for contact in contact_list:
		mobile_numbers = ""
		email_ids = ""
		if contact.get('mobile_no'):
			mobile_numbers+= str(contact.get('mobile_no'))+" (Primary Mobile)<br>"
		if contact.get('phone'):
			mobile_numbers+= str(contact.get('phone'))+" (Primary Phone)<br>"
		for mn in contact.phone_nos:
			if mn.phone != contact.get('mobile_no') or mn.phone != contact.get('phone'):
				mobile_numbers += str(mn.phone)+"<br>"

		if contact.get('email_id'):
			email_ids += str(contact.get('email_id'))+" (Primary Email)<br>"
		for em in contact.email_ids:
			if em.email_id != contact.get('email_id'):
				email_ids += str(em.email_id)+"<br>"
		con_ = ""
		con_ += "" + contact.first_name if contact.first_name else ""
		con_ += " " + contact.last_name if contact.last_name else ""
		con_ += " - " + contact.designation if contact.designation else ""
		con_ += "<br>" + mobile_numbers if mobile_numbers else ""
		con_ += "<br>" + email_ids if email_ids else ""
		
		contact_list_.append(str(con_))

	return contact_list_, address_list_

#-------------------------------- Charts ----------------------------------------------

@daffy.whitelist()
def get_all_leads_for_charts(from_date, to_date):
	return daffy.db.get_list('Lead',  fields=['name'], filters=[[
			'creation', 'between', [from_date, to_date]
		]])

@daffy.whitelist()
def get_active_leads_for_charts(from_date, to_date):
	return daffy.db.get_list('Lead',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Lost Quotation', 'Do Not Contact', 'Converted', 'Quotation', 'Opportunity']]
	})

@daffy.whitelist()
def get_active_opportunity_for_charts(from_date, to_date):
	return daffy.db.get_list('Opportunity',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Lost', 'Converted', 'Closed']]
	})

@daffy.whitelist()
def get_active_quotation_for_charts(from_date, to_date):
	return daffy.db.get_list('Quotation',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Lost']]
	})

@daffy.whitelist()
def get_lost_quotation_for_charts(from_date, to_date):
	return daffy.db.get_list('Quotation',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['in', ['Lost']]
	})


@daffy.whitelist()
def get_opportunity_value_for_charts(from_date, to_date):
	data =  daffy.db.get_list('Opportunity',  fields=['name', 'opportunity_amount'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Lost', 'Converted', 'Closed']]
	})
	
	return sum(x.opportunity_amount for x in data)

@daffy.whitelist()
def get_quotation_value_for_charts(from_date, to_date):
	data =  daffy.db.get_list('Quotation',  fields=['name', 'grand_total'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Lost']],
	})
	
	return sum(x.grand_total for x in data)

@daffy.whitelist()
def get_sales_order_value_for_charts(from_date, to_date):
	data =  daffy.db.get_list('Sales Order',  fields=['name', 'grand_total'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Closed', 'Cancelled', 'Completed', 'On Hold']]
	})
	
	return sum(x.grand_total for x in data)

@daffy.whitelist()
def get_lead_to_opportunity_for_charts(from_date, to_date):
	return daffy.db.get_list('Lead',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['in', ['Opportunity']]
	})

@daffy.whitelist()
def get_lead_to_quotation_for_charts(from_date, to_date):
	return daffy.db.get_list('Lead',  fields=['name'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['in', ['Quotation']]
	})

from daffy.utils import get_datetime, add_to_date

def get_date_filters(from_date=None, to_date=None):
	if from_date and to_date:
		return from_date, to_date
	else:
		to_date = get_datetime()
		from_date = add_to_date(to_date, months=-1)
		return from_date, to_date


@daffy.whitelist()
def get_chart_data(from_date=None, to_date=None):

	from_date, to_date = get_date_filters(from_date, to_date)

	total_leads = len(get_all_leads_for_charts(from_date, to_date))
	active_leads = len(get_active_leads_for_charts(from_date, to_date))
	active_opportunity = len(get_active_opportunity_for_charts(from_date, to_date))
	active_quotation = len(get_active_quotation_for_charts(from_date, to_date))
	lost_quotation = len(get_lost_quotation_for_charts(from_date, to_date))
	opportunity_value = get_opportunity_value_for_charts(from_date, to_date)
	quotation_value = get_quotation_value_for_charts(from_date, to_date)
	sales_order_value = get_sales_order_value_for_charts(from_date, to_date)

	lead_to_opportunity = 0
	lead_to_quotation = 0
	if active_leads:
		lead_to_opportunity = len(get_lead_to_opportunity_for_charts(from_date, to_date)) / active_leads * 100
		lead_to_quotation = len(get_lead_to_quotation_for_charts(from_date, to_date)) / active_leads * 100

	status_labels = []
	status_values = []

	all_leads = get_all_leads_for_charts(from_date, to_date)
	all_leads_ = [x.name for x in all_leads]

	#------------- Status Count ---------
	lead_status = []
	if len(all_leads_) > 1:
		lead_status = daffy.db.sql("""select count(status) as count, status
			from `tabLead` where name in {0} group by status
			""".format(tuple(all_leads_)), as_dict=1)
	elif len(all_leads_) == 1:
		lead_status = daffy.db.sql("""select count(status) as count, status
			from `tabLead` where name = '{0}' group by status
			""".format(all_leads_[0]), as_dict=1)

	total = sum(x.count for x in lead_status)
	for i in lead_status:
		status_labels.append(i.status)
		status_values.append(round(i.count/total * 100, 2))

	#--------------------- Opportunity Table ---------------
	active_opportunity_tab = get_active_opportunity_for_charts(from_date, to_date)
	active_opportunity_tab_ = [x.name for x in active_opportunity_tab]
	active_opportunity_tab_res = []

	if len(active_opportunity_tab_) > 1:
		active_opportunity_tab_res = daffy.db.sql("""select name, customer_name, opportunity_amount, probability
			from `tabOpportunity` where name in {0} order by opportunity_amount desc limit 5
			""".format(tuple(active_opportunity_tab_)), as_dict=1)
	elif len(active_opportunity_tab_) == 1:
		active_opportunity_tab_res = daffy.db.sql("""select name, customer_name, opportunity_amount, probability
			from `tabOpportunity` where name = '{0}' order by opportunity_amount desc limit 5
			""".format(active_opportunity_tab_[0]), as_dict=1)

	#--------------------- Quotation Table ---------------
	active_quotation_tab = get_active_quotation_for_charts(from_date, to_date)
	active_quotation_tab_ = [x.name for x in active_quotation_tab]
	active_quotation_tab_res = []

	if len(active_quotation_tab_) > 1:
		active_quotation_tab_res = daffy.db.sql("""select name, customer_name, grand_total
			from `tabQuotation` where name in {0} order by grand_total desc limit 5
			""".format(tuple(active_quotation_tab_)), as_dict=1)
	elif len(active_quotation_tab_) == 1:
		active_quotation_tab_res = daffy.db.sql("""select name, customer_name, grand_total
			from `tabQuotation` where name = '{0}' order by grand_total desc limit 5
			""".format(active_quotation_tab_[0]), as_dict=1)

	#--------------------- Sales Order Table ---------------
	sales_orders =  daffy.db.get_list('Sales Order',  fields=['name', 'grand_total'], filters={
			'creation': ['between', [from_date, to_date]],
			'status': ['not in', ['Closed', 'Cancelled', 'Completed', 'On Hold']]
	})
	sales_orders_ =  [x.name for x in sales_orders]
	sales_orders_tab_res = []

	if len(sales_orders_) > 1:
		sales_orders_tab_res = daffy.db.sql("""select name, customer, delivery_date, grand_total
			from `tabSales Order` where name in {0} order by grand_total desc limit 5
			""".format(tuple(sales_orders_)), as_dict=1)
	elif len(sales_orders_) == 1:
		sales_orders_tab_res = daffy.db.sql("""select name, customer, delivery_date, grand_total
			from `tabSales Order` where name = '{0}' order by grand_total desc limit 5
			""".format(sales_orders_[0]), as_dict=1)
	#-------------------------- Target Achieved ---------------------------

	total_achieved = []
	total_target = []
	target_achieved_perc = 0
	user = daffy.session.user
	emp = daffy.db.get_value('Employee', {'user_id': user}, 'name')
	if user and emp:
		sales_person = daffy.db.get_value('Sales Person', {'employee': emp}, 'name')

		if sales_person:
			total_target = daffy.db.sql("""select sum(target_amount) as amount, parent from `tabTarget Detail`
				where parenttype='Sales Person' and parent=%s""",(sales_person), as_dict=1)
	
			total_achieved = daffy.db.sql("""select sum(allocated_amount) as amount, sales_person from `tabSales Team`
				where parenttype='Sales Order' and sales_person=%s
				and modified between %s and %s""",(sales_person, from_date, to_date), as_dict=1)
	if total_target and total_achieved and total_target[0].amount and total_achieved[0].amount:
		target_achieved_perc = round(total_achieved[0].amount/total_target[0].amount * 100, 2)

	#------------------------- Lead Line Chart ---------------------------
	lead_line = []
	lead_line_labels = []
	lead_line_values = []
	if len(all_leads_) > 1:
		lead_line = daffy.db.sql("""select count(name) as count, date(creation) as date
			from `tabLead` where name in {0} group by date(creation)
			""".format(tuple(all_leads_)), as_dict=1)
	elif len(all_leads_) == 1:
		lead_line = daffy.db.sql("""select count(name) as count, date(creation) as date
			from `tabLead` where name = '{0}' group by date(creation)
			""".format(all_leads_[0]), as_dict=1)

	for i in lead_line:
		lead_line_labels.append(i.date)
		lead_line_values.append(i.count)

	return {
		"total_leads": total_leads,
		"active_leads": active_leads,
		"active_opportunity": active_opportunity,
		"active_quotation": active_quotation,
		"lost_quotation": lost_quotation,
		"opportunity_value": round(opportunity_value, 2),
		"quotation_value": round(quotation_value, 2),
		"sales_order_value": round(sales_order_value, 2),
		"lead_to_opportunity": round(lead_to_opportunity, 2),
		"lead_to_quotation": round(lead_to_quotation, 2),
		"status_labels": status_labels,
		"status_values": status_values,
		"opportunity_tab": active_opportunity_tab_res,
		"quotation_tab": active_quotation_tab_res,
		"sales_tab": sales_orders_tab_res,
		"target_achieved_perc": target_achieved_perc if target_achieved_perc else 0,
		"lead_line_labels": lead_line_labels,
		"lead_line_values": lead_line_values
		}
		



