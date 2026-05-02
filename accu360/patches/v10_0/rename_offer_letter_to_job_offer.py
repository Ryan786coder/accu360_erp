from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("Offer Letter") and not daffy.db.table_exists("Job Offer"):
		daffy.rename_doc("DocType", "Offer Letter", "Job Offer", force=True)
		daffy.rename_doc("DocType", "Offer Letter Term", "Job Offer Term", force=True)
		daffy.reload_doc("hr", "doctype", "job_offer")
		daffy.reload_doc("hr", "doctype", "job_offer_term")
		daffy.delete_doc("Print Format", "Offer Letter")