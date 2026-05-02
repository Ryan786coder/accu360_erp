# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
from daffy.model.document import Document
import daffy, accu360
from daffy.utils import cint, cstr, getdate, flt
from daffy import _
from daffy.utils import money_in_words
from accu360.accounts.doctype.payment_request.payment_request import make_payment_request
from daffy.utils.csvutils import getlink
from accu360.controllers.accounts_controller import AccountsController
from accu360.accounts.general_ledger import delete_gl_entries


class Fees(AccountsController):
	def set_indicator(self):
		"""Set indicator for portal"""
		if self.outstanding_amount > 0:
			self.indicator_color = "orange"
			self.indicator_title = _("Unpaid")
		if not self.grand_total_sales_invoice:
			self.indicator_color = "orange"
			self.indicator_title = _("Not Billed")
		if self.outstanding_amount == 0:
			self.indicator_color = "green"
			self.indicator_title = _("Paid")
	

	def validate(self):
		self.calculate_total()
		self.set_missing_accounts_and_fields()

	def set_missing_accounts_and_fields(self):
		if not self.company:
			self.company = daffy.defaults.get_defaults().company
		if not self.currency:
			self.currency = accu360.get_company_currency(self.company)
		if not (self.receivable_account and self.income_account and self.cost_center):
			accounts_details = daffy.get_all("Company",
				fields=["default_receivable_account", "default_income_account", "cost_center"],
				filters={"name": self.company})[0]
		if not self.receivable_account:
			self.receivable_account = accounts_details.default_receivable_account
		if not self.income_account:
			self.income_account = accounts_details.default_income_account
		if not self.cost_center:
			self.cost_center = accounts_details.cost_center
		if not self.student_email:
			self.student_email = self.get_student_emails()

	def get_student_emails(self):
		student_emails = daffy.db.sql_list("""
			select g.email_address
			from `tabGuardian` g, `tabStudent Guardian` sg
			where g.name = sg.guardian and sg.parent = %s and sg.parenttype = 'Student'
			and ifnull(g.email_address, '')!=''
		""", self.student)

		student_email_id = daffy.db.get_value("Student", self.student, "student_email_id")
		if student_email_id:
			student_emails.append(student_email_id)
		if student_emails:
			return ", ".join(list(set(student_emails)))
		else:
			return None


	def calculate_total(self):
		"""Calculates total amount."""
		self.grand_total = 0
		self.total = 0
		for d in self.components:
			self.total += d.amount

		discount = daffy.db.sql("""select apply_discount,discount_applicable_percentage,discount_applicable_amount from `tabProgram Enrollment` where student= %s and program= %s and academic_year= %s""", [self.student, self.program, self.academic_year], as_dict=1)
		
		if discount[0].apply_discount == "In Percentage":
			self.grand_total = self.total - (discount[0].discount_applicable_percentage*0.01*self.total)
			self.discount_amount = discount[0].discount_applicable_percentage*0.01*self.total
		if discount[0].apply_discount == "In Amount":
			self.grand_total = self.total - discount[0].discount_applicable_amount
			self.discount_amount = discount[0].discount_applicable_amount
		if discount[0].apply_discount == "":
			self.grand_total = self.total
			self.discount_amount = 0
		if not discount[0].apply_discount:
			self.grand_total = self.total
			self.discount_amount = 0

		self.outstanding_amount = self.grand_total
		self.grand_total_in_words = money_in_words(self.grand_total)

	def on_submit(self):

		#self.make_gl_entries()

		if self.send_payment_request and self.student_email:
			pr = make_payment_request(party_type="Student", party=self.student, dt="Fees",
					dn=self.name, recipient_id=self.student_email,
					submit_doc=True, use_dummy_message=True)
			daffy.msgprint(_("Payment request {0} created").format(getlink("Payment Request", pr.name)))

	def on_cancel(self):
		delete_gl_entries(voucher_type=self.doctype, voucher_no=self.name)
		# daffy.db.set(self, 'status', 'Cancelled')


	def make_gl_entries(self):
		if not self.grand_total:
			return
		student_gl_entries =  self.get_gl_dict({
			"account": self.receivable_account,
			"party_type": "Student",
			"party": self.student,
			"against": self.income_account,
			"debit": self.grand_total,
			"debit_in_account_currency": self.grand_total,
			"against_voucher": self.name,
			"against_voucher_type": self.doctype
		}, item=self)

		fee_gl_entry = self.get_gl_dict({
			"account": self.income_account,
			"against": self.student,
			"credit": self.grand_total,
			"credit_in_account_currency": self.grand_total,
			"cost_center": self.cost_center
		}, item=self)

		from accu360.accounts.general_ledger import make_gl_entries
		make_gl_entries([student_gl_entries, fee_gl_entry], cancel=(self.docstatus == 2),
			update_outstanding="Yes", merge_entries=False)

@daffy.whitelist()
def make_invoice(dt,dn):
	doc = daffy.get_doc(dt, dn)
	sales_invoice = daffy.new_doc("Sales Invoice")
	sales_invoice.student = doc.student
	sales_invoice.student_name = doc.student_name
	sales_invoice.customer = daffy.get_value("Student", doc.student, "customer")
	sales_invoice.due_date = getdate()
	sales_invoice.is_pos = '0'
	sales_invoice.fees_reference = doc.name
	sales_invoice.program = doc.program
	sales_invoice.course = doc.course
	sales_invoice.academic_year = doc.academic_year
	sales_invoice.discount_amount = doc.discount_amount

	for item in doc.components:
		item_line = sales_invoice.append("items")
		item_line.item_code = item.item_code
		item_line.item_name = item.fees_category
		item_line.description = item.description
		item_line.qty = 1
		item_line.uom = "Nos"
		item_line.conversion_factor = 1
		item_line.income_account = item.income_account
		item_line.expense_account = item.expense_account
		item_line.item_rate = item.amount
		item_line.rate = item.amount
		item_line.amount = item.amount
		item_line.cost_center = doc.cost_center
		item_line.fees = doc.name
		sales_invoice.set_missing_values()
	return sales_invoice


def get_fee_list(doctype, txt, filters, limit_start, limit_page_length=20, order_by="modified"):
	user = daffy.session.user
	student = daffy.db.sql("select name from `tabStudent` where student_email_id= %s", user)
	if student:
		return daffy. db.sql('''
			select name, program, due_date, grand_total - outstanding_amount as paid_amount,
			outstanding_amount, grand_total, currency
			from `tabFees`
			where student= %s and docstatus=1
			order by due_date asc limit {0} , {1}'''
			.format(limit_start, limit_page_length), student, as_dict = True)

def get_list_context(context=None):
	return {
		"show_sidebar": True,
		"show_search": True,
		'no_breadcrumbs': True,
		"title": _("Fees"),
		"get_list": get_fee_list,
		"row_template": "templates/includes/fee/fee_row.html"
	}