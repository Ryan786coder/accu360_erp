# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors

from __future__ import unicode_literals
import daffy

def execute():
	hr = daffy.db.get_value("Module Def", "HR")
	if hr == "Hr":
		daffy.rename_doc("Module Def", "Hr", "HR")
		daffy.db.set_value("Module Def", "HR", "module_name", "HR")

	daffy.clear_cache()
	daffy.setup_module_map()
