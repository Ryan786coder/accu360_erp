from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('assets', 'doctype', 'asset')
	daffy.reload_doc('assets', 'doctype', 'depreciation_schedule')

	daffy.db.sql("""
		update tabAsset a
		set calculate_depreciation = 1
		where exists(select ds.name from `tabDepreciation Schedule` ds where ds.parent=a.name)
	""")