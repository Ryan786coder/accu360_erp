# -*- coding: utf-8 -*-
# Copyright (c) 2015, ESS LLP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy import _
from daffy.model.document import Document
from daffy.utils import cint, cstr, getdate, flt
import dateutil
from daffy.model.naming import set_name_by_naming_series
from accu360.healthcare.doctype.healthcare_settings.healthcare_settings import get_receivable_account,get_income_account,send_registration_sms

class Patient(Document):
	def after_insert(self):
		if(daffy.db.get_value("Healthcare Settings", None, "manage_customer") == '1' and not self.customer):
			create_customer(self)
		if daffy.db.get_single_value('Healthcare Settings', 'collect_registration_fee'):
			daffy.db.set_value('Patient', self.name, 'status', 'Disabled')
		else:
			send_registration_sms(self)
		self.reload()

	def on_update(self):
		self.add_as_website_user()

	def add_as_website_user(self):
		if(self.email):
			if not daffy.db.exists ("User", self.email):
				user = daffy.get_doc({
					"doctype": "User",
					"first_name": self.patient_name,
					"email": self.email,
					"user_type": "Website User"
				})
				user.flags.ignore_permissions = True
				user.add_roles("Patient")

	def autoname(self):
		patient_master_name = daffy.defaults.get_global_default('patient_master_name')
		if patient_master_name == 'Patient Name':
			self.name = self.get_patient_name()
		else:
			set_name_by_naming_series(self)

	def get_patient_name(self):
		name = self.patient_name
		if daffy.db.get_value("Patient", name):
			count = daffy.db.sql("""select ifnull(MAX(CAST(SUBSTRING_INDEX(name, ' ', -1) AS UNSIGNED)), 0) from tabPatient
				 where name like %s""", "%{0} - %".format(name), as_list=1)[0][0]
			count = cint(count) + 1
			return "{0} - {1}".format(name, cstr(count))

		return name

	def get_age(self):
		age_str = ""
		if self.dob:
			born = getdate(self.dob)
			age = dateutil.relativedelta.relativedelta(getdate(), born)
			age_str = str(age.years) + ' ' + _("Years(s)") + ' ' + str(age.months) + ' ' + _("Month(s)") + ' ' + str(age.days) + ' ' + _("Day(s)")
		return age_str

	def invoice_patient_registration(self):
		daffy.db.set_value("Patient", self.name, "status", "Active")
		send_registration_sms(self)
		if(flt(daffy.get_value("Healthcare Settings", None, "registration_fee"))>0):
			company = daffy.defaults.get_user_default('company')
			if not company:
				company = daffy.db.get_value("Global Defaults", None, "default_company")
			sales_invoice = make_invoice(self.name, company)
			sales_invoice.save(ignore_permissions=True)
			return {'invoice': sales_invoice.name}

def create_customer(doc):
	customer_group = daffy.get_value("Selling Settings", None, "customer_group")
	territory = daffy.get_value("Selling Settings", None, "territory")
	if not (customer_group and territory):
		customer_group = "Commercial"
		territory = "Rest Of The World"
		daffy.msgprint(_("Please set default customer group and territory in Selling Settings"), alert=True)
	customer = daffy.get_doc({"doctype": "Customer",
	"customer_name": doc.patient_name,
	"customer_group": customer_group,
	"territory" : territory,
	"customer_type": "Individual"
	}).insert(ignore_permissions=True)
	daffy.db.set_value("Patient", doc.name, "customer", customer.name)
	daffy.msgprint(_("Customer {0} is created.").format(customer.name), alert=True)

def make_invoice(patient, company):
	sales_invoice = daffy.new_doc("Sales Invoice")
	sales_invoice.customer = daffy.get_value("Patient", patient, "customer")
	sales_invoice.due_date = getdate()
	sales_invoice.company = company
	sales_invoice.is_pos = '0'
	sales_invoice.debit_to = get_receivable_account(company)

	item_line = sales_invoice.append("items")
	item_line.item_name = "Registeration Fee"
	item_line.description = "Registeration Fee"
	item_line.qty = 1
	item_line.uom = "Nos"
	item_line.conversion_factor = 1
	item_line.income_account = get_income_account(None, company)
	item_line.rate = daffy.get_value("Healthcare Settings", None, "registration_fee")
	item_line.amount = item_line.rate
	sales_invoice.set_missing_values()
	return sales_invoice

@daffy.whitelist()
def get_patient_detail(patient):
	patient_dict = daffy.db.sql("""select * from tabPatient where name=%s""", (patient), as_dict=1)
	if not patient_dict:
		daffy.throw(_("Patient not found"))
	vital_sign = daffy.db.sql("""select * from `tabVital Signs` where patient=%s
		order by signs_date desc limit 1""", (patient), as_dict=1)

	details = patient_dict[0]
	if vital_sign:
		details.update(vital_sign[0])
	return details
