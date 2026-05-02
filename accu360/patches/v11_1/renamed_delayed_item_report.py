# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
    for report in ["Delayed Order Item Summary", "Delayed Order Summary"]:
        if daffy.db.exists("Report", report):
            daffy.delete_doc("Report", report)