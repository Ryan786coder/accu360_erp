from __future__ import unicode_literals
import daffy, os
from daffy import _

def execute():
	daffy.reload_doc("email", "doctype", "email_template")

	if not daffy.db.exists("Email Template", _('Leave Approval Notification')):
		base_path = daffy.get_app_path("accu360", "hr", "doctype")
		response = daffy.read_file(os.path.join(base_path, "leave_application/leave_application_email_template.html"))
		daffy.get_doc({
			'doctype': 'Email Template',
			'name': _("Leave Approval Notification"),
			'response': response,
			'subject': _("Leave Approval Notification"),
			'owner': daffy.session.user,
		}).insert(ignore_permissions=True)


	if not daffy.db.exists("Email Template", _('Leave Status Notification')):
		base_path = daffy.get_app_path("accu360", "hr", "doctype")
		response = daffy.read_file(os.path.join(base_path, "leave_application/leave_application_email_template.html"))
		daffy.get_doc({
			'doctype': 'Email Template',
			'name': _("Leave Status Notification"),
			'response': response,
			'subject': _("Leave Status Notification"),
			'owner': daffy.session.user,
		}).insert(ignore_permissions=True)

