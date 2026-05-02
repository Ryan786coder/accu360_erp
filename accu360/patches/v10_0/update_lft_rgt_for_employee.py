from __future__ import unicode_literals
import daffy
from daffy.utils.nestedset import rebuild_tree

def execute():
    """ assign lft and rgt appropriately """
    daffy.reload_doc("hr", "doctype", "employee")

    rebuild_tree("Employee", "reports_to")