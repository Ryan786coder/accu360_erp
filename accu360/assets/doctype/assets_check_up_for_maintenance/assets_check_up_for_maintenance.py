# -*- coding: utf-8 -*-
# Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document

class AssetsCheckUpForMaintenance(Document):
	def get_sub_item(self, doc):
		doc_a = daffy.get_doc("Sub Item",doc)
		list1 = []
		for t in doc_a.get("sub_item_details"):
			list1.append({
				'item_name':t.item_name,
				'item_description':t.item_description,
				'position':t.position
				})

		return list1

@daffy.whitelist()
def create_asset_repair(asset,asset_name,item_code,check_up_ref,repair_required):
	check_ref = daffy.new_doc("Asset Repair")
	check_ref.update({
		"asset_name": asset,
		"item_name": asset_name,
		"item_code": item_code,
		"asset_check_up_ref": check_up_ref,
		"repair_required": repair_required
	})
	return check_ref