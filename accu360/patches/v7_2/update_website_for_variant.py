from __future__ import unicode_literals
import daffy

def execute():
	# variant must have show_in_website = 0
	daffy.reload_doctype('Item')
	daffy.db.sql('''
		update tabItem set
			show_variant_in_website = 1,
			show_in_website = 0
		where
			show_in_website=1
			and ifnull(variant_of, "")!=""''')