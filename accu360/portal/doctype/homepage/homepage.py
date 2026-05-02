# -*- coding: utf-8 -*-
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.website.utils import delete_page_cache

class Homepage(Document):
	def validate(self):
		if not self.description:
			self.description = daffy._("This is an example website auto-generated from Accu360")
		delete_page_cache('home')

	def setup_items(self):
		for d in daffy.get_all('Item', fields=['name', 'item_name', 'description', 'image'],
			filters={'show_in_website': 1}, limit=3):

			doc = daffy.get_doc('Item', d.name)
			if not doc.route:
				# set missing route
				doc.save()
			self.append('products', dict(item_code=d.name,
				item_name=d.item_name, description=d.description, image=d.image))

