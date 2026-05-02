# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors

from __future__ import unicode_literals
import daffy

def execute():
	daffy.db.set_value("DocType", "Maintenance Schedule", "module", "Maintenance")
	daffy.db.set_value("DocType", "Maintenance Schedule Detail", "module", "Maintenance")
	daffy.db.set_value("DocType", "Maintenance Schedule Item", "module", "Maintenance")
	daffy.db.set_value("DocType", "Maintenance Visit", "module", "Maintenance")
	daffy.db.set_value("DocType", "Maintenance Visit Purpose", "module", "Maintenance")