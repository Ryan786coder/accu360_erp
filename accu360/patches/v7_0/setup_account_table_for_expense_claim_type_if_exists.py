from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("hr", "doctype", "expense_claim_type")
	daffy.reload_doc("hr", "doctype", "expense_claim_account")

	if not daffy.db.has_column('Expense Claim Type', 'default_account'):
		return

	for expense_claim_type in daffy.get_all("Expense Claim Type", fields=["name", "default_account"]):
		if expense_claim_type.default_account \
				and daffy.db.exists("Account", expense_claim_type.default_account):
			doc = daffy.get_doc("Expense Claim Type", expense_claim_type.name)
			doc.append("accounts", {
				"company": daffy.db.get_value("Account", expense_claim_type.default_account, "company"),
				"default_account": expense_claim_type.default_account,
			})
			doc.flags.ignore_mandatory = True
			doc.save(ignore_permissions=True)