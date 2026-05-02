from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('stock', 'doctype', 'item')
	daffy.db.sql("""update `tabItem` set publish_in_hub = 0""")
