from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'asset_maintenance_log_ref',
		'transactions': [
			{
				'label': _('Stock'),
				'items': ['Stock Entry', 'Material Request']
			},
			{
				'label': _('Purchase'),
				'items': ['Purchase Order', 'Purchase Invoice']
			},
			{
				'label': _('Gate Pass'),
				'items': ['Gate Pass']
			}
		]
	}
