from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("non_profit", "doctype", "member")
	old_named_members = daffy.get_all("Member", filters = {"name": ("not like", "MEM-%")})
	correctly_named_members = daffy.get_all("Member", filters = {"name": ("like", "MEM-%")})
	current_index = len(correctly_named_members)

	for member in old_named_members:
		current_index += 1
		daffy.rename_doc("Member", member["name"], "MEM-" + str(current_index).zfill(5))

	daffy.db.sql("""update `tabMember` set naming_series = 'MEM-'""")
