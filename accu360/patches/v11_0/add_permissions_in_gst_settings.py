import daffy
from accu360.regional.india.setup import add_permissions

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		return

	daffy.reload_doc("regional", "doctype", "lower_deduction_certificate")
	daffy.reload_doc("regional", "doctype", "gstr_3b_report")
	add_permissions()
