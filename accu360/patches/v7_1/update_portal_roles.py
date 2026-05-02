from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('Role')
	daffy.reload_doctype('User')
	for role_name in ('Customer', 'Supplier', 'Student'):
		if daffy.db.exists('Role', role_name):
			daffy.db.set_value('Role', role_name, 'desk_access', 0)
		else:
			daffy.get_doc(dict(doctype='Role', role_name=role_name, desk_access=0)).insert()


	# set customer, supplier roles
	for c in daffy.get_all('Contact', fields=['user'], filters={'ifnull(user, "")': ('!=', '')}):
		user = daffy.get_doc('User', c.user)
		user.flags.ignore_validate = True
		user.flags.ignore_mandatory = True
		user.save()


