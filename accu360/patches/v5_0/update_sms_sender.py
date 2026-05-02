# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.db.set_value("SMS Settings", "SMS Settings", "sms_sender_name",
		daffy.db.get_single_value("Global Defaults", "sms_sender_name"))
