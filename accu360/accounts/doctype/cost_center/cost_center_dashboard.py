from __future__ import unicode_literals

from daffy import _


def get_data():
	return {
		'fieldname': 'cost_center',
		'reports': [
			{
				'label': _('Reports'),
				'items': ['Budget Variance Report', 'General Ledger']
			}
		]
	}