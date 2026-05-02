# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	"""save default letterhead to set default_letter_head_content"""
	try:
		letter_head = daffy.get_doc("Letter Head", {"is_default": 1})
		letter_head.save()
	except daffy.DoesNotExistError:
		pass
