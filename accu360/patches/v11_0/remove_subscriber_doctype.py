from __future__ import unicode_literals
import daffy
from daffy.model.utils.rename_field import rename_field

def execute():
	""" copy subscribe field to customer """
	daffy.reload_doc("accounts","doctype","subscription")

	if daffy.db.exists("DocType", "Subscriber"):
		if daffy.db.has_column('Subscription','subscriber'):
			daffy.db.sql("""
				update `tabSubscription` s1
				set customer=(select customer from tabSubscriber where name=s1.subscriber)
			""")

		daffy.delete_doc("DocType", "Subscriber")