# -*- coding: utf-8 -*-
# Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

from daffy.utils import cstr
from daffy import msgprint, throw, _

from daffy.model.document import Document
from daffy.model.naming import parse_naming_series
from daffy.permissions import get_doctypes_with_read

class BranchSettings(Document):

	def get_transactions(self, arg=None):
		doctypes = list(set(daffy.db.sql_list("""select parent
				from `tabDocField` df where fieldname='naming_series'""")
			+ daffy.db.sql_list("""select dt from `tabCustom Field`
				where fieldname='naming_series'""")))

		doctypes = list(set(get_doctypes_with_read()).intersection(set(doctypes)))
		prefixes = ""
		for d in doctypes:
			options = ""
			try:
				options = self.get_options(d)
			except daffy.DoesNotExistError:
				daffy.msgprint(_('Unable to find DocType {0}').format(d))
				#daffy.pass_does_not_exist_error()
				continue

			if options:
				prefixes = prefixes + "\n" + options
		prefixes.replace("\n\n", "\n")
		prefixes = prefixes.split("\n")

		custom_prefixes = daffy.get_all('DocType', fields=["autoname"],
			filters={"name": ('not in', doctypes), "autoname":('like', '%.#%'), 'module': ('not in', ['Core'])})
		if custom_prefixes:
			prefixes = prefixes + [d.autoname.rsplit('.', 1)[0] for d in custom_prefixes]

		prefixes = "\n".join(sorted(prefixes))

		return {
			"transactions": "\n".join([''] + sorted(doctypes)),
			"prefixes": prefixes
		}

	def get_options(self, arg=None):
		if daffy.get_meta(arg or self.select_doc_for_series).get_field("naming_series"):
			return daffy.get_meta(arg or self.select_doc_for_series).get_field("naming_series").options

@daffy.whitelist()
def get_branch_name(doctype, series):
	if doctype and series:
		branch = daffy.db.sql("""select branch from `tabBranch Settings Item` bsi join
			`tabBranch Settings` bs on bsi.parent=bs.name where select_doc_for_series=%s
			and series=%s""", (doctype, series), as_dict=1)
		
		return branch[0].branch if branch else ""

