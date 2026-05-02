from __future__ import unicode_literals
import daffy

from accu360.setup.install import create_compact_item_print_custom_field

def execute():
	create_compact_item_print_custom_field()
	daffy.db.set_value("Print Settings", None, "compact_item_print", 1)
