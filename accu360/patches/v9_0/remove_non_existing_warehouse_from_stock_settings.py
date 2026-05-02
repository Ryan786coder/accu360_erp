from __future__ import unicode_literals
import daffy

def execute():
	default_warehouse = daffy.db.get_value("Stock Settings", None, "default_warehouse")
	if default_warehouse:
		if not daffy.db.get_value("Warehouse", {"name": default_warehouse}):
			daffy.db.set_value("Stock Settings", None, "default_warehouse", "")