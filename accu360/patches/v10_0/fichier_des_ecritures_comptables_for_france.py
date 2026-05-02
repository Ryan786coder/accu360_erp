# Copyright (c) 2018, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from accu360.setup.doctype.company.company import install_country_fixtures

def execute():
	daffy.reload_doc('regional', 'report', 'fichier_des_ecritures_comptables_[fec]')
	for d in daffy.get_all('Company', filters = {'country': 'France'}):
		install_country_fixtures(d.name)
