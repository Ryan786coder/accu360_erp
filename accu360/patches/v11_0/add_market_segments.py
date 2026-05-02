from __future__ import unicode_literals

import daffy
from daffy import _
from accu360.setup.setup_wizard.operations.install_fixtures import add_market_segments

def execute():
	daffy.reload_doc('crm', 'doctype', 'market_segment')

	daffy.local.lang = daffy.db.get_default("lang") or 'en'

	add_market_segments()