from __future__ import unicode_literals
import daffy

def get_context(context):
	context.no_cache = True
	chapter = daffy.get_doc('Chapter', daffy.form_dict.name)
	if daffy.session.user!='Guest':
		if daffy.session.user in [d.user for d in chapter.members if d.enabled == 1]:
			context.already_member = True
		else:
			if daffy.request.method=='GET':
				pass
			elif daffy.request.method=='POST':
				chapter.append('members', dict(
					user=daffy.session.user,
					introduction=daffy.form_dict.introduction,
					website_url=daffy.form_dict.website_url,
					enabled=1
				))
				chapter.save(ignore_permissions=1)
				daffy.db.commit()

	context.chapter = chapter
