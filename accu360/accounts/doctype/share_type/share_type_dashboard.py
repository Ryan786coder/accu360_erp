from __future__ import unicode_literals

from daffy import _


def get_data():
	return {
		'fieldname': 'share_type',
		'transactions': [
			{
				'label': _('References'),
				'items': ['Share Transfer', 'Shareholder']
			}
		]
	}
