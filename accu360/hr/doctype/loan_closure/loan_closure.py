# -*- coding: utf-8 -*-
# Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.utils import flt, rounded, add_months, nowdate, getdate
class LoanClosure(Document):

	def validate(self):
		if not self.closure_amount:
			daffy.throw("One or more fields missing !")

	def set_loan_details(self, loan=None):
		pre_closure_percent = 0
		pre_closure_amount = 0

		principal_amount = self.get_principal_repay_from_salary(loan)
		if not daffy.db.get_value("Loan", loan, "repay_from_salary"):
			principal_amount = self.get_principal_standard(loan)

		loan_doc = daffy.get_doc("Loan", loan)

		if not daffy.db.get_value("Loan Type", loan_doc.loan_type, "loan_pre_closure_check"):
			principal_amount = daffy.db.get_value("Loan", loan, "total_amount_paid")

		if daffy.db.get_value("Loan Type", loan_doc.loan_type, "loan_pre_closure_check"):
			pre_closure_percent = daffy.db.get_value("Loan Type", loan_doc.loan_type, "pre_closure_percent")
			pre_closure_amount = rounded(((loan_doc.loan_amount - principal_amount)*pre_closure_percent)/100)

		return {
			"loan_amount": loan_doc.loan_amount,
			"paid_amount": principal_amount,
			"pre_closure_percent": pre_closure_percent,
			"closure_charge": pre_closure_amount,
			"balance_left": rounded(loan_doc.loan_amount - principal_amount),
			"closure_amount": rounded(((loan_doc.loan_amount - principal_amount) + pre_closure_amount))
			}

	def get_principal_repay_from_salary(self, loan):
		principal_amount = daffy.db.sql("""select sum(principal_amount) as principal_amount
			from `tabFlexible Loan` where loan_id = %s""", (loan), as_list=1)
		return principal_amount[0][0]

	def get_principal_standard(self, loan):
		principal_amount = daffy.db.sql("""select sum(principal_amount) as principal_amount
			from `tabRepayment Schedule` where paid=1 and parent = %s""", (loan), as_list=1)
		return principal_amount[0][0]


@daffy.whitelist()
def make_loan_closure_entry(loan_closure, loan, total_payment, closure_charge):
	loan_doc = daffy.get_doc("Loan", loan)
	
	principal_amount = rounded(float(total_payment) - float(closure_charge))
	journal_entry = daffy.new_doc('Journal Entry')
	journal_entry.voucher_type = 'Bank Entry'
	journal_entry.user_remark = 'Against Loan: {0} from Loan Closure: {1}'.format(loan, loan_closure)
	journal_entry.company = loan_doc.company
	journal_entry.loan_closure = loan_closure
	journal_entry.posting_date = nowdate()
	account_amt_list = []

	account_amt_list.append({
		"account": loan_doc.payment_account,
		"debit_in_account_currency": total_payment,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	account_amt_list.append({
		"account": loan_doc.loan_account,
		"credit_in_account_currency": principal_amount,
		"party_type": loan_doc.applicant_type,
		"party": loan_doc.applicant,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	account_amt_list.append({
		"account": loan_doc.interest_income_account,
		"credit_in_account_currency": closure_charge,
		"reference_type": "Loan",
		"reference_name": loan,
		})
	journal_entry.set("accounts", account_amt_list)
	journal_entry.save()

	return journal_entry.as_dict()
