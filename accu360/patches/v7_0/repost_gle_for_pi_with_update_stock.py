# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cint

def execute():
	daffy.reload_doctype("Purchase Invoice")

	for pi in daffy.db.sql("""select name from `tabPurchase Invoice` 
		where company in(select name from tabCompany where enable_perpetual_inventory = 1) and 
		update_stock=1 and docstatus=1 order by posting_date asc""", as_dict=1):
		
			daffy.db.sql("""delete from `tabGL Entry` 
				where voucher_type = 'Purchase Invoice' and voucher_no = %s""", pi.name)
				
			pi_doc = daffy.get_doc("Purchase Invoice", pi.name)
			pi_doc.make_gl_entries(repost_future_gle=False)
			daffy.db.commit()