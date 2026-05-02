from __future__ import unicode_literals
import daffy

def execute():
	if not daffy.db.exists("Party Type", "Student"):
		party = daffy.new_doc("Party Type")
		party.party_type = "Student"
		party.save()
