from __future__ import unicode_literals
import os

import daffy
from daffy import _


def execute():
	daffy.reload_doc("email", "doctype", "email_template")
	daffy.reload_doc("stock", "doctype", "delivery_settings")

	if not daffy.db.exists("Email Template", _("Dispatch Notification")):
		base_path = daffy.get_app_path("accu360", "stock", "doctype")
		response = daffy.read_file(os.path.join(base_path, "delivery_trip/dispatch_notification_template.html"))

		daffy.get_doc({
			"doctype": "Email Template",
			"name": _("Dispatch Notification"),
			"response": response,
			"subject": _("Your order is out for delivery!"),
			"owner": daffy.session.user,
		}).insert(ignore_permissions=True)

	delivery_settings = daffy.get_doc("Delivery Settings")
	delivery_settings.dispatch_template = _("Dispatch Notification")
	delivery_settings.save()
