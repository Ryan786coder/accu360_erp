# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy


from daffy.utils import flt
from daffy import _

from daffy.utils.nestedset import NestedSet, get_root_of

class Territory(NestedSet):
	nsm_parent_field = 'parent_territory'

	def validate(self):
		self.update_central_level()
		self.update_sub_level()

		if not self.parent_territory:
			self.parent_territory = get_root_of("Territory")

		for d in self.get('targets') or []:
			if not flt(d.target_qty) and not flt(d.target_amount):
				daffy.throw(_("Either target qty or target amount is mandatory"))

	def on_update(self):
		super(Territory, self).on_update()
		self.validate_one_root()

	def update_central_level(self):
		if self.parent_territory == "All Territories":
			self.zone = "Level 1 (Central Zone)"

	def update_sub_level(self):
		parent = daffy.db.get_value("Territory", self.parent_territory, "zone")
		if parent == "Level 1 (Central Zone)":
			self.zone = "Level 2 (State)"
		elif parent == "Level 2 (State)":
			self.zone = "Level 3 (District)"
		elif parent == "Level 3 (District)":
			self.zone = "Level 4 (Sub Zone)"

def on_doctype_update():
	daffy.db.add_index("Territory", ["lft", "rgt"])