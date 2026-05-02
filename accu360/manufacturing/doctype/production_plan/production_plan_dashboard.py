from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'production_plan',
		'transactions': [
			{
				'label': _('Transactions'),
				'items': ['Work Order', 'Material Request','Multi Work Order']
			},
		]
	}
