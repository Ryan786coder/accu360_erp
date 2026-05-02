from __future__ import unicode_literals

from daffy import _


def get_data():
	return {
		'fieldname': 'bank',
		'transactions': [
			{
				'label': _('Bank Details'),
				'items': ['Bank Account', 'Bank Guarantee']
			}
		]
	}
