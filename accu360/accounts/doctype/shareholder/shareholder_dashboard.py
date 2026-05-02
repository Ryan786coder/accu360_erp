from __future__ import unicode_literals

from daffy import _


def get_data():
	return {
		'fieldname': 'shareholder',
		'non_standard_fieldnames': {
			'Share Transfer': 'to_shareholder'
		},
		'transactions': [
			{
				'items': ['Share Transfer']
			}
		]
	}
