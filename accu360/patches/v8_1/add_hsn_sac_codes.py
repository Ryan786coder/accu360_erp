from __future__ import unicode_literals
import daffy
from accu360.regional.india.setup import setup

def execute():
	company = daffy.get_all('Company', filters = {'country': 'India'})
	if not company:
		return

	# call setup for india
	setup(patch=True)