# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

from daffy.model.document import Document
from daffy.model.rename_doc import bulk_rename

class RenameTool(Document):
	pass

@daffy.whitelist()
def get_doctypes():
	return daffy.db.sql_list("""select name from tabDocType
		where allow_rename=1 and module!='Core' order by name""")

@daffy.whitelist()
def upload(select_doctype=None, rows=None):
	from daffy.utils.csvutils import read_csv_content_from_attached_file
	if not select_doctype:
		select_doctype = daffy.form_dict.select_doctype

	if not daffy.has_permission(select_doctype, "write"):
		raise daffy.PermissionError

	rows = read_csv_content_from_attached_file(daffy.get_doc("Rename Tool", "Rename Tool"))

	return bulk_rename(select_doctype, rows=rows)

