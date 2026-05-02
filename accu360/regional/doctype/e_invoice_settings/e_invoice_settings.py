# -*- coding: utf-8 -*-
# Copyright (c) 2020, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt
from __future__ import unicode_literals

import daffy
from daffy import _
from daffy.model.document import Document

class EInvoiceSettings(Document):
	def validate(self):
		if self.enable and not self.credentials:
			daffy.throw(_('You must add atleast one credentials to be able to use E Invoicing.'))

