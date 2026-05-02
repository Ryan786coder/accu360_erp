from __future__ import unicode_literals
import daffy
from daffy.utils.nestedset import rebuild_tree

def execute():
	daffy.reload_doc("setup", "doctype", "company")
	rebuild_tree('Company', 'parent_company')
