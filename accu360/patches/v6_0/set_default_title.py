from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Quotation")
	daffy.db.sql("""update tabQuotation set title = customer_name""")

	daffy.reload_doctype("Sales Order")
	daffy.db.sql("""update `tabSales Order` set title = customer_name""")

	daffy.reload_doctype("Delivery Note")
	daffy.db.sql("""update `tabDelivery Note` set title = customer_name""")

	daffy.reload_doctype("Material Request")
	daffy.db.sql("""update `tabMaterial Request` set title = material_request_type""")

	daffy.reload_doctype("Supplier Quotation")
	daffy.db.sql("""update `tabSupplier Quotation` set title = supplier_name""")

	daffy.reload_doctype("Purchase Order")
	daffy.db.sql("""update `tabPurchase Order` set title = supplier_name""")

	daffy.reload_doctype("Purchase Receipt")
	daffy.db.sql("""update `tabPurchase Receipt` set title = supplier_name""")

	daffy.reload_doctype("Purchase Invoice")
	daffy.db.sql("""update `tabPurchase Invoice` set title = supplier_name""")

	daffy.reload_doctype("Stock Entry")
	daffy.db.sql("""update `tabStock Entry` set title = purpose""")

	daffy.reload_doctype("Sales Invoice")
	daffy.db.sql("""update `tabSales Invoice` set title = customer_name""")

	daffy.reload_doctype("Expense Claim")
	daffy.db.sql("""update `tabExpense Claim` set title = employee_name""")
