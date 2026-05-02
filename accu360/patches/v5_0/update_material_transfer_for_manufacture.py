from __future__ import unicode_literals
import daffy

def execute():
	daffy.db.sql("""update `tabStock Entry` set purpose='Material Transfer for Manufacture'
		where ifnull(work_order, '')!='' and purpose='Material Transfer'""")
