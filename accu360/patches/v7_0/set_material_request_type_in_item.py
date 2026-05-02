from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Item")
	if "default_bom" in daffy.db.get_table_columns("Item"):
		daffy.db.sql("""update `tabItem` 
			set default_material_request_type = (
				case 
					when (default_bom is not null and default_bom != '')
					then 'Manufacture' 
					else 'Purchase' 
				end )""")
				
	else:
		daffy.db.sql("update tabItem set default_material_request_type='Purchase'")