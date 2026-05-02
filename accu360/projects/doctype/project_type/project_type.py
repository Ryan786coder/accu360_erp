# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
from daffy.model.document import Document
import daffy
from daffy import _

class ProjectType(Document):
	def on_trash(self):
		if self.name == "External":
			daffy.throw(_("You cannot delete Project Type 'External'"))