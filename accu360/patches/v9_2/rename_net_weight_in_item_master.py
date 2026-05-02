from __future__ import unicode_literals
import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	daffy.reload_doc("stock", "doctype", "item")
	if daffy.db.has_column('Item', 'net_weight'):
		rename_field("Item", "net_weight", "weight_per_unit")
