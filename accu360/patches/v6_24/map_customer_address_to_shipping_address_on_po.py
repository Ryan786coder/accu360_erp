# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Purchase Order")
	
	if not daffy.db.has_column("Purchase Order", "shipping_address"):
		return
		
	if not daffy.db.has_column("Purchase Order", "customer_address"):
		return
	
	daffy.db.sql("""update `tabPurchase Order` set shipping_address=customer_address, 
		shipping_address_display=customer_address_display""")
	
	daffy.db.commit()