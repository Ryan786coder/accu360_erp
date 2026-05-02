from __future__ import unicode_literals
import daffy
import accu360

def execute():
	daffy.reload_doc('portal', 'doctype', 'homepage_featured_product')
	daffy.reload_doc('portal', 'doctype', 'homepage')
	daffy.reload_doc('portal', 'doctype', 'products_settings')
	daffy.reload_doctype('Item')
	daffy.reload_doctype('Item Group')

	website_settings = daffy.get_doc('Website Settings', 'Website Settings')
	if daffy.db.exists('Web Page', website_settings.home_page):
		header = daffy.db.get_value('Web Page', website_settings.home_page, 'header')
		if header and header.startswith("<div class='hero text-center'>"):
			homepage = daffy.get_doc('Homepage', 'Homepage')
			homepage.company = accu360.get_default_company() or daffy.get_all("Company")[0].name
			if '<h1>' in header:
				homepage.tag_line = header.split('<h1>')[1].split('</h1>')[0] or 'Default Website'
			else:
				homepage.tag_line = 'Default Website'
			homepage.setup_items()
			homepage.save()

			website_settings.home_page = 'home'
			website_settings.save()

