from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'stock_entry_ref',
		'transactions': [
			{
				'label': _('Delivery Trip'),
				'items': ['Internal Delivery Trip']
			},
			{
				'label': _('Gate Pass'),
				'items': ['Gate Pass']
			}
		]
	}
	
