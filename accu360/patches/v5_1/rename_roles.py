from __future__ import unicode_literals
import daffy

def execute():
	if not daffy.db.exists("Role", "Stock User"):
		daffy.rename_doc("Role", "Material User", "Stock User")
	if not daffy.db.exists("Role", "Stock Manager"):
		daffy.rename_doc("Role", "Material Manager", "Stock Manager")
	if not daffy.db.exists("Role", "Item Manager"):
		daffy.rename_doc("Role", "Material Master Manager", "Item Manager")
