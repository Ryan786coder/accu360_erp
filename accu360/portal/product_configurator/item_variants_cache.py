import daffy

class ItemVariantsCacheManager:
	def __init__(self, item_code):
		self.item_code = item_code

	def get_item_variants_data(self):
		val = daffy.cache().hget('item_variants_data', self.item_code)

		if not val:
			self.build_cache()

		return daffy.cache().hget('item_variants_data', self.item_code)


	def get_attribute_value_item_map(self):
		val = daffy.cache().hget('attribute_value_item_map', self.item_code)

		if not val:
			self.build_cache()

		return daffy.cache().hget('attribute_value_item_map', self.item_code)


	def get_item_attribute_value_map(self):
		val = daffy.cache().hget('item_attribute_value_map', self.item_code)

		if not val:
			self.build_cache()

		return daffy.cache().hget('item_attribute_value_map', self.item_code)


	def get_optional_attributes(self):
		val = daffy.cache().hget('optional_attributes', self.item_code)

		if not val:
			self.build_cache()

		return daffy.cache().hget('optional_attributes', self.item_code)

	def get_ordered_attribute_values(self):
		val = daffy.cache().get_value('ordered_attribute_values_map')
		if val: return val

		all_attribute_values = daffy.db.get_all('Item Attribute Value',
			['attribute_value', 'idx', 'parent'], order_by='idx asc')

		ordered_attribute_values_map = daffy._dict({})
		for d in all_attribute_values:
			ordered_attribute_values_map.setdefault(d.parent, []).append(d.attribute_value)

		daffy.cache().set_value('ordered_attribute_values_map', ordered_attribute_values_map)
		return ordered_attribute_values_map

	def build_cache(self):
		parent_item_code = self.item_code

		attributes = [a.attribute for a in daffy.db.get_all('Item Variant Attribute',
			{'parent': parent_item_code}, ['attribute'], order_by='idx asc')
		]

		item_variants_data = daffy.db.get_all('Item Variant Attribute',
			{'variant_of': parent_item_code}, ['parent', 'attribute', 'attribute_value'],
			order_by='name',
			as_list=1
		)

		disabled_items = set([i.name for i in daffy.db.get_all('Item', {'disabled': 1})])

		attribute_value_item_map = daffy._dict({})
		item_attribute_value_map = daffy._dict({})

		item_variants_data = [r for r in item_variants_data if r[0] not in disabled_items]
		for row in item_variants_data:
			item_code, attribute, attribute_value = row
			# (attr, value) => [item1, item2]
			attribute_value_item_map.setdefault((attribute, attribute_value), []).append(item_code)
			# item => {attr1: value1, attr2: value2}
			item_attribute_value_map.setdefault(item_code, {})[attribute] = attribute_value

		optional_attributes = set()
		for item_code, attr_dict in item_attribute_value_map.items():
			for attribute in attributes:
				if attribute not in attr_dict:
					optional_attributes.add(attribute)

		daffy.cache().hset('attribute_value_item_map', parent_item_code, attribute_value_item_map)
		daffy.cache().hset('item_attribute_value_map', parent_item_code, item_attribute_value_map)
		daffy.cache().hset('item_variants_data', parent_item_code, item_variants_data)
		daffy.cache().hset('optional_attributes', parent_item_code, optional_attributes)

	def clear_cache(self):
		keys = ['attribute_value_item_map', 'item_attribute_value_map', 'item_variants_data', 'optional_attributes']

		for key in keys:
			daffy.cache().hdel(key, self.item_code)

	def rebuild_cache(self):
		self.clear_cache()
		enqueue_build_cache(self.item_code)


def build_cache(item_code):
	daffy.cache().hset('item_cache_build_in_progress', item_code, 1)
	i = ItemVariantsCacheManager(item_code)
	i.build_cache()
	daffy.cache().hset('item_cache_build_in_progress', item_code, 0)

def enqueue_build_cache(item_code):
	if daffy.cache().hget('item_cache_build_in_progress', item_code):
		return
	daffy.enqueue(build_cache, item_code=item_code, queue='long')
