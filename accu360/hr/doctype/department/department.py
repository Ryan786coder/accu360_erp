# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils.nestedset import NestedSet, get_root_of
from accu360.utilities.transaction_base import delete_events
from daffy.model.document import Document

class Department(NestedSet):
	nsm_parent_field = 'parent_department'

	def autoname(self):
		root = get_root_of("Department")
		if root and self.department_name != root:
			self.name = get_abbreviated_name(self.department_name, self.company)
		else:
			self.name = self.department_name

	def validate(self):
		if not self.parent_department:
			root = get_root_of("Department")
			if root:
				self.parent_department = root

	def before_rename(self, old, new, merge=False):
		# renaming consistency with abbreviation
		if not daffy.get_cached_value('Company',  self.company,  'abbr') in new:
			new = get_abbreviated_name(new, self.company)

		return new

	def on_update(self):
		NestedSet.on_update(self)

	def on_trash(self):
		super(Department, self).on_trash()
		delete_events(self.doctype, self.name)

def on_doctype_update():
	daffy.db.add_index("Department", ["lft", "rgt"])

def get_abbreviated_name(name, company):
	abbr = daffy.get_cached_value('Company',  company,  'abbr')
	new_name = '{0} - {1}'.format(name, abbr)
	return new_name

@daffy.whitelist()
def get_children(doctype, parent=None, company=None, is_root=False):
	condition = ''
	var_dict = {
		"name": get_root_of("Department"),
		"parent": parent,
		"company": company,
	}
	if company == parent:
		condition = "name=%(name)s"
	elif company:
		condition = "parent_department=%(parent)s and company=%(company)s"
	else:
		condition = "parent_department = %(parent)s"

	return daffy.db.sql("""
		select
			name as value,
			is_group as expandable
		from `tab{doctype}`
		where
			{condition}
		order by name""".format(doctype=doctype, condition=condition), var_dict, as_dict=1)

@daffy.whitelist()
def add_node():
	from daffy.desk.treeview import make_tree_args
	args = daffy.form_dict
	args = make_tree_args(**args)

	if args.parent_department == args.company:
		args.parent_department = None

	daffy.get_doc(args).insert()
