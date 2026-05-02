from __future__ import unicode_literals
import daffy
from accu360.setup.install import create_default_success_action

def execute():
	daffy.reload_doc("core", "doctype", "success_action")
	create_default_success_action()
