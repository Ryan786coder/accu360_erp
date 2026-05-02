from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Contact")
	daffy.db.sql("""update tabContact, tabUser set tabContact.user = tabUser.name
		where tabContact.email_id = tabUser.email""")
