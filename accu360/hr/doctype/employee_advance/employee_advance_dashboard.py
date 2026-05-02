from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'employee_advance',
        'non_standard_fieldnames': {
            'Payment Entry': 'reference_name',
            'Journal Entry': 'reference_name'
        },
		'transactions': [
			{
				'items': ['Expense Claim']
			},
			{
				'items': ['Payment Entry', 'Journal Entry']
			}
		]
	}
