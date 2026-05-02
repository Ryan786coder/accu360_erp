# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy import _

def execute():
	for print_heading in (_("Credit Note"), _("Debit Note")):
		if not daffy.db.exists("Print Heading", print_heading):
			daffy.get_doc({
				"doctype": "Print Heading",
				"print_heading": print_heading
			}).insert()
