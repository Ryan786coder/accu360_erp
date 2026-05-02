from __future__ import unicode_literals
from daffy import _


def get_data():
	return {
		'fieldname': 'material_request',
		'internal_links': {
			'Project': ['items', 'project'],
		},
		'transactions': [
			{
				'label': _('Related'),
				'items': ['Request for Quotation', 'Supplier Quotation', 'Purchase Order', 'Stock Entry', 'Pick List','Project']
			},
			{
				'label': _('Manufacturing'),
				'items': ['Work Order']
			}
		]
	}
