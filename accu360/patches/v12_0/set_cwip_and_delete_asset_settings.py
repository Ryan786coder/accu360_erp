from __future__ import unicode_literals
import daffy
from daffy.utils import cint


def execute():
	'''Get 'Disable CWIP Accounting value' from Asset Settings, set it in 'Enable Capital Work in Progress Accounting' field
	in Company, delete Asset Settings '''

	if daffy.db.exists("DocType", "Asset Settings"):
		daffy.reload_doctype("Asset Category")
		cwip_value = daffy.db.get_single_value("Asset Settings", "disable_cwip_accounting")
		
		daffy.db.sql("""UPDATE `tabAsset Category` SET enable_cwip_accounting = %s""", cint(cwip_value))

		daffy.db.sql("""DELETE FROM `tabSingles` where doctype = 'Asset Settings'""")
		daffy.delete_doc_if_exists("DocType", "Asset Settings")