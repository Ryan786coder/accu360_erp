from __future__ import unicode_literals
import daffy

def execute():
	daffy.delete_doc_if_exists("DocType", "BOM Replace Tool")

	daffy.reload_doctype("BOM")
	daffy.db.sql("update tabBOM set conversion_rate=1 where conversion_rate is null or conversion_rate=0")
	daffy.db.sql("update tabBOM set set_rate_of_sub_assembly_item_based_on_bom=1")