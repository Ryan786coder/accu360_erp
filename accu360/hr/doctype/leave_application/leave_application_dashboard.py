from __future__ import unicode_literals

from daffy import _


def get_data():
	return {
		'fieldname': 'leave_application',
		'heatmap': True,
		'transactions': [
			{
				'items': ['Attendance']
			}
		],
        'reports': [
			{
                'label': _('Reports'),
				'items': ['Employee Leave Balance']
			}
		]
    }