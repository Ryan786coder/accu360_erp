# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt
from __future__ import unicode_literals


import daffy
# test_records = daffy.get_test_records('Designation')

def create_designation(**args):
    args = daffy._dict(args)
    if daffy.db.exists("Designation", args.designation_name or "_Test designation"):
        return daffy.get_doc("Designation", args.designation_name or "_Test designation")

    designation = daffy.get_doc({
        "doctype": "Designation",
        "designation_name": args.designation_name or "_Test designation",
        "description": args.description or "_Test description"
    })
    designation.save()
    return designation