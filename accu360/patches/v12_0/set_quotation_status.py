from __future__ import unicode_literals
import daffy

def execute():

	daffy.db.sql(""" UPDATE `tabQuotation` set status = 'Open'
		where docstatus = 1 and status = 'Submitted' """)