# -*- coding: utf-8 -*-
# Copyright (c) 2021, NanoInformatics and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy

from daffy.utils import cstr
from daffy import msgprint, throw, _

from daffy.model.document import Document
from daffy.model.naming import parse_naming_series
from daffy.permissions import get_doctypes_with_read

class ItemGroupNamingSeries(Document):
	def get_transactions(self, arg=None):
		doctypes = list(set(daffy.db.sql_list("""select parent
				from `tabDocField` df where fieldname='naming_series' and parent='Item'""")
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
def get_item_group_name(doctype, series):
	if doctype and series:
		item_group = daffy.db.sql("""select item_group from `tabItem Group Naming Series Item` bsi join
			`tabItem Group Naming Series` bs on bsi.parent=bs.name where select_doc_for_series=%s
			and series=%s""", (doctype, series), as_dict=1)
		
		return item_group[0].item_group if item_group else ""

@daffy.whitelist()
def get_item_naming_series(doctype, item_group):
	if doctype and item_group:
		series = daffy.db.sql("""select series from `tabItem Group Naming Series Item` bsi join
			`tabItem Group Naming Series` bs on bsi.parent=bs.name where select_doc_for_series=%s
			and item_group=%s""", (doctype, item_group), as_dict=1)
		
		return series[0].series if series else ""
