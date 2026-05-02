from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('setup', 'doctype', 'currency_exchange')
	daffy.db.sql("""update `tabCurrency Exchange` set for_buying = 1, for_selling = 1""")