# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

def execute(filters=None):
	columns, data = [], []
	columns = [{
		'fieldname': 'lead_owner',
		'label': 'Lead Owner',
		'fieldtype': 'Data',
		"width": 180
		}]
	fields = daffy.db.sql("""select distinct(status) as status from `tabLead`""", as_dict=1)
	
	for field in fields:
		columns.append({
			'fieldname': field.status.lower(),
			'label': str(field.status)+" (%)",
			'fieldtype': 'Float',
			"width": 100,
			'precision': 2
			})

	cond = ""
	for field in fields:
		cond+= ", COUNT(CASE WHEN status='{0}' THEN 1 ELSE NULL END) as '{1}'".format(field.status, field.status.lower())

	leads = daffy.db.sql("""select lead_owner {0} from `tabLead` group by lead_owner;""".format(cond), as_dict=1)
	for lead in leads:
		total_leads = daffy.db.sql("""select count(name) as total_leads from `tabLead`
			where lead_owner=%s""",(lead.lead_owner), as_dict=1)
		
		if total_leads and total_leads[0]:
			total_leads_ = total_leads[0].total_leads
		else:
			total_leads_ = 1

		for field in fields:
			if lead[field.status.lower()]:
				lead[field.status.lower()] = (lead[field.status.lower()]/total_leads_)*100
		data.append(lead)
	return columns, data