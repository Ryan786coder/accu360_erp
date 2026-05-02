from __future__ import unicode_literals
import daffy
from accu360.regional.india import states

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		return

	if not daffy.db.get_value("Custom Field", filters={'fieldname':'gst_state'}):
		return

	daffy.db.sql("update `tabCustom Field` set options=%s where fieldname='gst_state'", '\n'.join(states))
	daffy.db.sql("update `tabAddress` set gst_state='Chhattisgarh' where gst_state='Chattisgarh'")
	daffy.db.sql("update `tabAddress` set gst_state_number='05' where gst_state='Uttarakhand'")
