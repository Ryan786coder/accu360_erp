from __future__ import unicode_literals
import daffy

def execute():
	if not daffy.db.exists("Party Type", "Member"):
		daffy.reload_doc("non_profit", "doctype", "member")
		party = daffy.new_doc("Party Type")
		party.party_type = "Member"
		party.save()
