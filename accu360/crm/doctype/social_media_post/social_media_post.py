# -*- coding: utf-8 -*-
# Copyright (c) 2020, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy import _
import datetime

class SocialMediaPost(Document):
	def validate(self):
		if self.scheduled_time:
			current_time = daffy.utils.now_datetime()
			scheduled_time = daffy.utils.get_datetime(self.scheduled_time)
			if scheduled_time < current_time:
				daffy.throw(_("Invalid Scheduled Time"))

	def submit(self):
		if self.scheduled_time:
			self.post_status = "Scheduled"
		super(SocialMediaPost, self).submit()

	def post(self):
		try:
			if self.twitter and not self.twitter_post_id:
				twitter = daffy.get_doc("Twitter Settings")
				twitter_post = twitter.post(self.text, self.image)
				self.db_set("twitter_post_id", twitter_post.id)
			if self.linkedin and not self.linkedin_post_id:
				linkedin = daffy.get_doc("LinkedIn Settings")
				linkedin_post = linkedin.post(self.linkedin_post, self.image)
				self.db_set("linkedin_post_id", linkedin_post.headers['X-RestLi-Id'].split(":")[-1])
			self.db_set("post_status", "Posted")

		except:
			self.db_set("post_status", "Error")
			title = _("Error while POSTING {0}").format(self.name)
			traceback = daffy.get_traceback()
			daffy.log_error(message=traceback , title=title)

def process_scheduled_social_media_posts():
	posts = daffy.get_list("Social Media Post", filters={"post_status": "Scheduled", "docstatus":1}, fields= ["name", "scheduled_time","post_status"])
	start = daffy.utils.now_datetime()
	#end = start + datetime.timedelta(minutes=10)
	for post in posts:
		if post.scheduled_time:
			post_time = daffy.utils.get_datetime(post.scheduled_time)
			if post_time < start:
				publish('Social Media Post', post.name)

@daffy.whitelist()
def publish(doctype, name):
	sm_post = daffy.get_doc(doctype, name)
	sm_post.post()
	daffy.db.commit()
