from __future__ import unicode_literals
import daffy
from daffy import _

def execute():
	daffy.reload_doc('stock', 'doctype', 'item')
	language = daffy.get_single("System Settings").language

	if language and language.startswith('en'): return

	daffy.local.lang = language

	all_domains = daffy.get_hooks("domains")

	for domain in all_domains:
		translated_domain = _(domain, lang=language)
		if daffy.db.exists("Domain", translated_domain):
			#if domain already exists merged translated_domain and domain
			merge = False
			if daffy.db.exists("Domain", domain):
				merge=True

			daffy.rename_doc("Domain", translated_domain, domain, ignore_permissions=True, merge=merge)

	domain_settings = daffy.get_single("Domain Settings")
	active_domains = [d.domain for d in domain_settings.active_domains]
	
	try:
		for domain in active_domains:
			domain = daffy.get_doc("Domain", domain)
			domain.setup_domain()

			if int(daffy.db.get_single_value('System Settings', 'setup_complete')):
				domain.setup_sidebar_items()
				domain.setup_desktop_icons()
				domain.set_default_portal_role()
	except daffy.LinkValidationError:
		pass