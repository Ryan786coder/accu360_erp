from __future__ import unicode_literals
import daffy

from accu360.setup.install import create_print_zero_amount_taxes_custom_field

def execute():
	daffy.reload_doc('printing', 'doctype', 'print_style')
	daffy.reload_doc('printing', 'doctype', 'print_settings')
	create_print_zero_amount_taxes_custom_field()