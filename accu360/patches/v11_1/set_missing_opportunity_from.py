from __future__ import unicode_literals
import daffy

def execute():

	daffy.reload_doctype("Opportunity")
	if daffy.db.has_column("Opportunity", "enquiry_from"):
		daffy.db.sql(""" UPDATE `tabOpportunity` set opportunity_from = enquiry_from
			where ifnull(opportunity_from, '') = '' and ifnull(enquiry_from, '') != ''""")

	if daffy.db.has_column("Opportunity", "lead") and daffy.db.has_column("Opportunity", "enquiry_from"):
		daffy.db.sql(""" UPDATE `tabOpportunity` set party_name = lead
			where enquiry_from = 'Lead' and ifnull(party_name, '') = '' and ifnull(lead, '') != ''""")

	if daffy.db.has_column("Opportunity", "customer") and daffy.db.has_column("Opportunity", "enquiry_from"):
		daffy.db.sql(""" UPDATE `tabOpportunity` set party_name = customer
			 where enquiry_from = 'Customer' and ifnull(party_name, '') = '' and ifnull(customer, '') != ''""")
