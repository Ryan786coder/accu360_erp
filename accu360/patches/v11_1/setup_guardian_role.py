from __future__ import unicode_literals
import daffy

def execute():
	if 'Education' in daffy.get_active_domains() and not daffy.db.exists("Role", "Guardian"):
		doc = daffy.new_doc("Role")
		doc.update({
			"role_name": "Guardian",
			"desk_access": 0
		})

		doc.insert(ignore_permissions=True)
