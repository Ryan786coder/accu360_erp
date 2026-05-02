# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.utils import cint
from dateutil.relativedelta import relativedelta

class ManufacturingSettings(Document):
	pass

def get_mins_between_operations():
	return relativedelta(minutes=cint(daffy.db.get_single_value("Manufacturing Settings",
		"mins_between_operations")) or 10)

@daffy.whitelist()
def is_material_consumption_enabled():
	if not hasattr(daffy.local, 'material_consumption'):
		daffy.local.material_consumption = cint(daffy.db.get_single_value('Manufacturing Settings',
			'material_consumption'))

	return daffy.local.material_consumption