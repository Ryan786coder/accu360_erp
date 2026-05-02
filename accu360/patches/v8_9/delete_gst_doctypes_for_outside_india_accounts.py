from __future__ import unicode_literals
import daffy

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		if daffy.db.exists("DocType", "GST Settings"):
			daffy.delete_doc("DocType", "GST Settings")
			daffy.delete_doc("DocType", "GST HSN Code")
		
			for report_name in ('GST Sales Register', 'GST Purchase Register',
				'GST Itemised Sales Register', 'GST Itemised Purchase Register'):

				daffy.delete_doc('Report', report_name)