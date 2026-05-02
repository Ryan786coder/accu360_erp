from __future__ import unicode_literals
from daffy import _

def get_data():
	return {
		'fieldname': 'applicant',
		'non_standard_fieldnames': {
			'Journal Entry': 'reference_name',
			'Salary Slip': 'employee',
			'Loan Closure': 'loan'
			},
		'transactions': [
			{
				'label': _('Applicant'),
				'items': ['Loan Application']
			},

			{
				'label': _('Account'),
				'items': ['Journal Entry']
			},
			{
				'label': _('Employee'),
				'items': ['Salary Slip']
			},
			{
				'label': _('Closure'),
				'items': ['Loan Closure']
			}
		]
	}
