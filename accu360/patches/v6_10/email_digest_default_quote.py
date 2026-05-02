from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Email Digest")
	daffy.db.sql("update `tabEmail Digest` set add_quote = 1")
