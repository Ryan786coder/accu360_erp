# -*- coding: utf-8 -*-
# Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class InternalDeliveryTrip(Document):
	pass

@daffy.whitelist()
def check_multi_trip(d_name):
	data = daffy.db.sql("""
		SELECT
		tpi.load_in,
		tpi.load_out
		FROM `tabInternal Delivery Trip` tp
		JOIN `tabMulti Trips` tpi
		ON tp.name = tpi.parent
		WHERE tp.name=%s
		""", (d_name),as_dict=1)

	for item in data:
		
		if item.load_in != item.load_out or item.load_in==0 or item.load_out==0:
	
			#daffy.throw("Trips not fully completed.")
			return item

