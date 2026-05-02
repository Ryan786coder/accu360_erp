# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy, math, json
import accu360
from daffy import _
from daffy.utils import flt, rounded, add_months, nowdate, getdate
from accu360.controllers.accounts_controller import AccountsController

class Loan(AccountsController):
	def validate(self):
		validate_repayment_method(self.repayment_method, self.loan_amount, self.monthly_repayment_amount, self.repayment_periods)
		self.set_missing_fields()
		self.make_repayment_schedule()
		self.set_repayment_period()
		self.calculate_totals()
		self.set_status(from_validate=True)
		self.validate_repayment_start_date()

	def validate_repayment_start_date(self):
		if getdate(self.repayment_start_date) < getdate(self.posting_date):
			daffy.throw("Set Repayment start date after Posting Date !")

	def set_missing_fields(self):
		if not self.company:
			self.company = accu360.get_default_company()

		if not self.posting_date:
			self.posting_date = nowdate()

		if self.loan_type and not self.rate_of_interest:
			self.rate_of_interest = daffy.db.get_value("Loan Type", self.loan_type, "rate_of_interest")

		if self.repayment_method == "Repay Over Number of Periods":
			self.monthly_repayment_amount = get_monthly_repayment_amount(self.repayment_method, self.loan_amount, self.rate_of_interest, self.repayment_periods)

		if self.status == "Repaid/Closed":
			self.total_amount_paid = self.total_payment


	def make_jv_entry(self):
		self.check_permission('write')
		journal_entry = daffy.new_doc('Journal Entry')
		journal_entry.voucher_type = 'Bank Entry'
		journal_entry.user_remark = _('Against Loan: {0}').format(self.name)
		journal_entry.company = self.company
		journal_entry.posting_date = nowdate()

		account_amt_list = []

		account_amt_list.append({
			"account": self.loan_account,
			"party_type": self.applicant_type,
			"party": self.applicant,
			"debit_in_account_currency": self.loan_amount,
			"reference_type": "Loan",
			"reference_name": self.name,
			})
		account_amt_list.append({
			"account": self.payment_account,
			"credit_in_account_currency": self.loan_amount,
			"reference_type": "Loan",
			"reference_name": self.name,
			})
		journal_entry.set("accounts", account_amt_list)
		return journal_entry.as_dict()

	def make_repayment_schedule(self):
		self.repayment_schedule = []
		payment_date = self.repayment_start_date
		balance_amount = self.loan_amount
		while(balance_amount > 0):
			interest_amount = rounded(balance_amount * flt(self.rate_of_interest) / (12*100))
			principal_amount = self.monthly_repayment_amount - interest_amount
			balance_amount = rounded(balance_amount + interest_amount - self.monthly_repayment_amount)

			if balance_amount < 0:
				principal_amount += balance_amount
				balance_amount = 0.0

			total_payment = principal_amount + interest_amount
			self.append("repayment_schedule", {
				"payment_date": payment_date,
				"principal_amount": principal_amount,
				"interest_amount": interest_amount,
				"total_payment": total_payment,
				"balance_loan_amount": balance_amount
			})
			next_payment_date = add_months(payment_date, 1)
			payment_date = next_payment_date

	def make_repayment_schedule_for_flexible_loan(self):
		self.repayment_schedule = []
		self.total_interest_payable = 0
		self.total_payment = 0

		entries = daffy.db.sql("""select posting_date, repayment_amount, interest_amount, balance_amount, loan_balance
				from `tabFlexible Loan` where loan_id = %s and docstatus=1 order by creation asc""",(self.name), as_dict=1)

		for entry in entries:
			principal_amount = rounded(entry.repayment_amount - entry.interest_amount)

			self.append("repayment_schedule", {
				"payment_date": entry.posting_date,
				"principal_amount": principal_amount if principal_amount > 0 else 0,
				"interest_amount": entry.interest_amount,
				"total_payment": entry.repayment_amount,
				"balance_loan_amount": entry.balance_amount,
				"paid": 1
			})

		if entries and entries[-1]:
			balance_amount = entries[-1].get('balance_amount')
			payment_date = entries[-1].get('posting_date')

		if not entries:
			payment_date = self.repayment_start_date
			balance_amount = self.loan_amount
			

		while(balance_amount > 0):

			next_payment_date = add_months(payment_date, 1)
			payment_date = next_payment_date


			interest_amount = rounded((balance_amount * (self.rate_of_interest/100)) / 12)
			principal_amount = self.monthly_repayment_amount - interest_amount
			balance_amount = rounded(balance_amount + interest_amount - self.monthly_repayment_amount)

			if balance_amount < 0:
				principal_amount += balance_amount
				balance_amount = 0.0

			total_payment = principal_amount + interest_amount
			self.append("repayment_schedule", {
				"payment_date": payment_date,
				"principal_amount": principal_amount,
				"interest_amount": interest_amount,
				"total_payment": total_payment,
				"balance_loan_amount": balance_amount
			})
			

		for schedule in self.repayment_schedule:
			self.total_interest_payable +=schedule.interest_amount
			self.total_payment += schedule.total_payment
			
		self.save()


	def set_repayment_period(self):
		if self.repayment_method == "Repay Fixed Amount per Period":
			repayment_periods = len(self.repayment_schedule)

			self.repayment_periods = repayment_periods

	def calculate_totals(self):
		self.total_payment = 0
		self.total_interest_payable = 0
		self.total_amount_paid = 0
		for schedule in self.repayment_schedule:
			self.total_payment += schedule.total_payment
			self.total_interest_payable +=schedule.interest_amount
			if schedule.paid:
				self.total_amount_paid += schedule.total_payment

	def update_total_amount_paid(self):
		total_amount_paid = 0
		for schedule in self.repayment_schedule:
			if schedule.paid:
				total_amount_paid += schedule.total_payment
		daffy.db.set_value("Loan", self.name, "total_amount_paid", total_amount_paid)

	def set_status(self, from_validate=False):
		disbursement = self.get_disbursement_entry()
		disbursement_date = None
		self.status = "Draft"

		if (not disbursement or disbursement.disbursed_amount == 0) and self.docstatus == 1:
			self.status = "Sanctioned"
		if disbursement:
			self.validate_disbursed_amount_and_loan_amount(disbursement.disbursed_amount)
			if disbursement.disbursed_amount == self.loan_amount and disbursement.disbursed_amount != 0:
				self.status = "Disbursed"
				disbursement_date = disbursement.posting_date
				self.validate_disbursement_date(disbursement_date, self.status)

		if round(self.total_amount_paid) >= round(self.total_payment):
			self.status = "Repaid/Closed"

		if not from_validate:
			daffy.db.set_value("Loan", self.name, "status", self.status)
			if disbursement_date:
				daffy.db.set_value("Loan", self.name, "disbursement_date", disbursement_date)

	def validate_disbursement_date(self, disbursement_date, loan_status):
		if self.status != "Disbursed" and loan_status == 'Disbursed' and getdate(disbursement_date) > getdate(daffy.db.get_value("Loan", self.name, "repayment_start_date")):
			daffy.throw(_("Disbursement Date cannot be after Loan Repayment Start Date"))


	def validate_disbursed_amount_and_loan_amount(self, disbursed_amount):
		if disbursed_amount > self.loan_amount:
			daffy.throw(_("Disbursed Amount cannot be greater than Loan Amount {0}").format(self.loan_amount))

	def get_disbursement_entry(self):
		return daffy.db.sql("""
			select posting_date, ifnull(sum(credit_in_account_currency), 0) as disbursed_amount
			from `tabGL Entry`
			where account = %s and against_voucher_type = 'Loan' and against_voucher = %s
		""", (self.payment_account, self.name), as_dict=1)[0]

def validate_repayment_method(repayment_method, loan_amount, monthly_repayment_amount, repayment_periods):
	if repayment_method == "Repay Over Number of Periods" and not repayment_periods:
		daffy.throw(_("Please enter Repayment Periods"))

	if repayment_method == "Repay Fixed Amount per Period":
		if not monthly_repayment_amount:
			daffy.throw(_("Please enter repayment Amount"))
		if monthly_repayment_amount > loan_amount:
			daffy.throw(_("Monthly Repayment Amount cannot be greater than Loan Amount"))

def get_monthly_repayment_amount(repayment_method, loan_amount, rate_of_interest, repayment_periods):
	if rate_of_interest:
		monthly_interest_rate = flt(rate_of_interest) / (12 *100)
		monthly_repayment_amount = math.ceil((loan_amount * monthly_interest_rate *
			(1 + monthly_interest_rate)**repayment_periods) \
			/ ((1 + monthly_interest_rate)**repayment_periods - 1))
	else:
		monthly_repayment_amount = math.ceil(flt(loan_amount) / repayment_periods)
	return monthly_repayment_amount

@daffy.whitelist()
def get_loan_application(loan_application):
	loan = daffy.get_doc("Loan Application", loan_application)
	if loan:
		return loan.as_dict()

@daffy.whitelist()
def make_repayment_entry(payment_rows, loan, company, loan_account, applicant_type, applicant, \
	payment_account=None, interest_income_account=None):

	if isinstance(payment_rows, daffy.string_types):
		payment_rows_list = json.loads(payment_rows)
	else:
		daffy.throw(_("No repayments available for Journal Entry"))

	if payment_rows_list:
		row_name = list(set(d["name"] for d in payment_rows_list))
	else:
		daffy.throw(_("No repayments selected for Journal Entry"))
	total_payment = 0
	principal_amount = 0
	interest_amount = 0
	for d in payment_rows_list:
		total_payment += d["total_payment"]
		principal_amount += d["principal_amount"]
		interest_amount += d["interest_amount"]

	journal_entry = daffy.new_doc('Journal Entry')
	journal_entry.voucher_type = 'Bank Entry'
	journal_entry.user_remark = _('Against Loan: {0}').format(loan)
	journal_entry.company = company
	journal_entry.posting_date = nowdate()
	journal_entry.paid_loan = json.dumps(row_name)
	account_amt_list = []

	account_amt_list.append({
		"account": payment_account,
		"debit_in_account_currency": total_payment,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	account_amt_list.append({
		"account": loan_account,
		"credit_in_account_currency": principal_amount,
		"party_type": applicant_type,
		"party": applicant,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	account_amt_list.append({
		"account": interest_income_account,
		"credit_in_account_currency": interest_amount,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	journal_entry.set("accounts", account_amt_list)

	return journal_entry.as_dict()

@daffy.whitelist()
def make_jv_entry(loan, company, loan_account, applicant_type, applicant, loan_amount,payment_account=None):

	journal_entry = daffy.new_doc('Journal Entry')
	journal_entry.voucher_type = 'Bank Entry'
	journal_entry.user_remark = _('Against Loan: {0}').format(loan)
	journal_entry.company = company
	journal_entry.posting_date = nowdate()
	account_amt_list = []

	account_amt_list.append({
		"account": loan_account,
		"debit_in_account_currency": loan_amount,
		"party_type": applicant_type,
		"party": applicant,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	account_amt_list.append({
		"account": payment_account,
		"credit_in_account_currency": loan_amount,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	journal_entry.set("accounts", account_amt_list)
	return journal_entry.as_dict()
