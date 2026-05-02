# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy, json
from daffy.model.document import Document
from daffy import _
from daffy.desk.search import sanitize_searchfield

class BankGuarantee(Document):
	def validate(self):
		if not (self.customer or self.supplier):
			daffy.throw(_("Select the customer or supplier."))

	def on_submit(self):
		if not self.bank_guarantee_number:
			daffy.throw(_("Enter the Bank Guarantee Number before submittting."))
		if not self.name_of_beneficiary:
			daffy.throw(_("Enter the name of the Beneficiary before submittting."))
		if not self.bank:
			daffy.throw(_("Enter the name of the bank or lending institution before submittting."))

@daffy.whitelist()
def get_vouchar_detials(column_list, doctype, docname):
	column_list = json.loads(column_list)
	for col in column_list:
		sanitize_searchfield(col) 
	return daffy.db.sql(''' select {columns} from `tab{doctype}` where name=%s'''
		.format(columns=", ".join(column_list), doctype=doctype), docname, as_dict=1)[0]
