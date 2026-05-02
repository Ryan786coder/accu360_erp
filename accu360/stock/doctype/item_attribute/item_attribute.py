# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy import _
from daffy.utils import flt

from accu360.controllers.item_variant import (validate_is_incremental,
	validate_item_attribute_value, InvalidItemAttributeValueError)


class ItemAttributeIncrementError(daffy.ValidationError): pass

class ItemAttribute(Document):
	def __setup__(self):
		self.flags.ignore_these_exceptions_in_test = [InvalidItemAttributeValueError]

	def validate(self):
		daffy.flags.attribute_values = None
		self.validate_numeric()
		self.validate_duplication()

	def on_update(self):
		self.validate_exising_items()

	def validate_exising_items(self):
		'''Validate that if there are existing items with attributes, they are valid'''
		attributes_list = [d.attribute_value for d in self.item_attribute_values]

		for item in daffy.db.sql('''select i.name, iva.attribute_value as value
			from `tabItem Variant Attribute` iva, `tabItem` i where iva.attribute = %s
			and iva.parent = i.name and i.has_variants = 0''', self.name, as_dict=1):
			if self.numeric_values:
				validate_is_incremental(self, self.name, item.value, item.name)
			else:
				validate_item_attribute_value(attributes_list, self.name, item.value, item.name, from_variant=False)

	def validate_numeric(self):
		if self.numeric_values:
			self.set("item_attribute_values", [])
			if self.from_range is None or self.to_range is None:
				daffy.throw(_("Please specify from/to range"))

			elif flt(self.from_range) >= flt(self.to_range):
				daffy.throw(_("From Range has to be less than To Range"))

			if not self.increment:
				daffy.throw(_("Increment cannot be 0"), ItemAttributeIncrementError)
		else:
			self.from_range = self.to_range = self.increment = 0

	def validate_duplication(self):
		values, abbrs = [], []
		for d in self.item_attribute_values:
			d.abbr = d.abbr.upper()
			if d.attribute_value in values:
				daffy.throw(_("{0} must appear only once").format(d.attribute_value))
			values.append(d.attribute_value)

			if d.abbr in abbrs:
				daffy.throw(_("{0} must appear only once").format(d.abbr))
			abbrs.append(d.abbr)
