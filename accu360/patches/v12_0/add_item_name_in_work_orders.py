import daffy


def execute():
	daffy.reload_doc("manufacturing", "doctype", "work_order")

	daffy.db.sql("""
		UPDATE
			`tabWork Order` wo
				JOIN `tabItem` item ON wo.production_item = item.item_code
		SET
			wo.item_name = item.item_name
	""")
	daffy.db.commit()