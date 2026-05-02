# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy import _

def execute():
	# delete custom field if exists
	for doctype, fieldname in (('Issue', 'issue_type'), ('Opportunity', 'opportunity_type')):
		custom_field = daffy.db.get_value("Custom Field", {"fieldname": fieldname, 'dt': doctype})
		if custom_field:
			daffy.delete_doc("Custom Field", custom_field, ignore_permissions=True)

	daffy.reload_doc('support', 'doctype', 'issue_type')
	daffy.reload_doc('support', 'doctype', 'issue')
	daffy.reload_doc('crm', 'doctype', 'opportunity_type')
	daffy.reload_doc('crm', 'doctype', 'opportunity')

	# rename enquiry_type -> opportunity_type
	from daffy.model.utils.rename_field import rename_field
	rename_field('Opportunity', 'enquiry_type', 'opportunity_type')

	# create values if already set
	for opts in (('Issue', 'issue_type', 'Issue Type'),
		('Opportunity', 'opportunity_type', 'Opportunity Type')):
		for d in daffy.db.sql('select distinct {0} from `tab{1}`'.format(opts[1], opts[0])):
			if d[0] and not daffy.db.exists(opts[2], d[0]):
				daffy.get_doc(dict(doctype = opts[2], name=d[0])).insert()

	# fixtures
	for name in ('Hub', _('Sales'), _('Support'), _('Maintenance')):
		if not daffy.db.exists('Opportunity Type', name):
			daffy.get_doc(dict(doctype = 'Opportunity Type', name=name)).insert()
