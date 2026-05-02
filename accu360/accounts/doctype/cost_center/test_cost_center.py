# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt
from __future__ import unicode_literals


import daffy
test_records = daffy.get_test_records('Cost Center')



def create_cost_center(**args):
	args = daffy._dict(args)
	if args.cost_center_name:
		company = args.company or "_Test Company"
		company_abbr = daffy.db.get_value("Company", company, "abbr")
		cc_name = args.cost_center_name + " - " + company_abbr
		if not daffy.db.exists("Cost Center", cc_name):
			cc = daffy.new_doc("Cost Center")
			cc.company = args.company or "_Test Company"
			cc.cost_center_name = args.cost_center_name
			cc.is_group = args.is_group or 0
			cc.parent_cost_center = args.parent_cost_center or "_Test Company - _TC"
			cc.insert()



