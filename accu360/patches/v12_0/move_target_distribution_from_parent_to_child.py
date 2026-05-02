# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
    daffy.reload_doc("setup", "doctype", "target_detail")

    for d in ['Sales Person', 'Sales Partner', 'Territory']:
        daffy.db.sql("""
            UPDATE `tab{child_doc}`, `tab{parent_doc}`
            SET
                `tab{child_doc}`.distribution_id = `tab{parent_doc}`.distribution_id
            WHERE
                `tab{child_doc}`.parent = `tab{parent_doc}`.name
                and `tab{parent_doc}`.distribution_id is not null and `tab{parent_doc}`.distribution_id != ''
        """.format(parent_doc = d, child_doc = "Target Detail"))

    daffy.delete_doc("Report", "Sales Partner-wise Transaction Summary")
    daffy.delete_doc("Report", "Sales Person Target Variance Item Group-Wise")
    daffy.delete_doc("Report", "Territory Target Variance Item Group-Wise")