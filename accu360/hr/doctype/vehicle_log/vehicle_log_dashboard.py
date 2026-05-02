from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'vehicle_log',
		'transactions': [
			{
				'label': _('Fuel Issue'),
				'items': ['Stock Entry']
			}
		]
	}
