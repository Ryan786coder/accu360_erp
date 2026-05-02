# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class PartyType(Document):
	pass

@daffy.whitelist()
@daffy.validate_and_sanitize_search_inputs
def get_party_type(doctype, txt, searchfield, start, page_len, filters):
	cond = ''
	if filters and filters.get('account'):
		account_type = daffy.db.get_value('Account', filters.get('account'), 'account_type')
		cond = "and account_type = '%s'" % account_type

	return daffy.db.sql("""select name from `tabParty Type`
			where `{key}` LIKE %(txt)s {cond}
			order by name limit %(start)s, %(page_len)s"""
			.format(key=searchfield, cond=cond), {
				'txt': '%' + txt + '%',
				'start': start, 'page_len': page_len
			})
