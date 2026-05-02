from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("Data Migration Connector"):
		daffy.db.sql("""
			UPDATE `tabData Migration Connector`
			SET hostname = 'https://hubmarket.org'
			WHERE connector_name = 'Hub Connector'
		""")