from __future__ import unicode_literals
import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	if daffy.db.table_exists("Employee Loan Application") and not daffy.db.table_exists("Loan Application"):
		daffy.rename_doc("DocType", "Employee Loan Application", "Loan Application", force=True)

	if daffy.db.table_exists("Employee Loan") and not daffy.db.table_exists("Loan"):
		daffy.rename_doc("DocType", "Employee Loan", "Loan", force=True)

	daffy.reload_doc("hr", "doctype", "loan_application")
	daffy.reload_doc("hr", "doctype", "loan")
	daffy.reload_doc("hr", "doctype", "salary_slip_loan")

	for doctype in ['Loan', 'Salary Slip Loan']:
		if daffy.db.has_column(doctype, 'employee_loan_account'):
			rename_field(doctype, "employee_loan_account", "loan_account")

	columns = {'employee': 'applicant', 'employee_name': 'applicant_name'}
	for doctype in ['Loan Application', 'Loan']:
		daffy.db.sql(""" update `tab{doctype}` set applicant_type = 'Employee' """
			.format(doctype=doctype))
		for column, new_column in columns.items():
			if daffy.db.has_column(doctype, column):
				rename_field(doctype, column, new_column)

		daffy.delete_doc('DocType', doctype)