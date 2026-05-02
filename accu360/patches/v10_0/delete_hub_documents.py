from __future__ import unicode_literals

import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	for dt, dn in (("Page", "Hub"), ("DocType", "Hub Settings"), ("DocType", "Hub Category")):
		daffy.delete_doc(dt, dn, ignore_missing=True)

	if daffy.db.exists("DocType", "Data Migration Plan"):
		data_migration_plans = daffy.get_all("Data Migration Plan", filters={"module": 'Hub Node'})
		for plan in data_migration_plans:
			plan_doc = daffy.get_doc("Data Migration Plan", plan.name)
			for m in plan_doc.get("mappings"):
				daffy.delete_doc("Data Migration Mapping", m.mapping, force=True)
			docs = daffy.get_all("Data Migration Run", filters={"data_migration_plan": plan.name})
			for doc in docs:
				daffy.delete_doc("Data Migration Run", doc.name)
			daffy.delete_doc("Data Migration Plan", plan.name)
