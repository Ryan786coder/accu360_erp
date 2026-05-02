from __future__ import unicode_literals
import daffy
from six import iteritems

def execute():
	daffy.reload_doctype('Landed Cost Taxes and Charges')

	company_account_map = daffy._dict(daffy.db.sql("""
		SELECT name, expenses_included_in_valuation from `tabCompany`
	"""))

	for company, account in iteritems(company_account_map):
		daffy.db.sql("""
			UPDATE
				`tabLanded Cost Taxes and Charges` t, `tabLanded Cost Voucher` l
			SET
				t.expense_account = %s
			WHERE
				l.docstatus = 1
				AND l.company = %s
				AND t.parent = l.name
		""", (account, company))

		daffy.db.sql("""
			UPDATE
				`tabLanded Cost Taxes and Charges` t, `tabStock Entry` s
			SET
				t.expense_account = %s
			WHERE
				s.docstatus = 1
				AND s.company = %s
				AND t.parent = s.name
		""", (account, company))