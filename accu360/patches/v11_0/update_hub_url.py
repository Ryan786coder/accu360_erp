from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('hub_node', 'doctype', 'Marketplace Settings')
	daffy.db.set_value('Marketplace Settings', 'Marketplace Settings', 'marketplace_url', 'https://hubmarket.org')
