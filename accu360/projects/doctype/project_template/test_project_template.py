# -*- coding: utf-8 -*-
# Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest

class TestProjectTemplate(unittest.TestCase):
	pass

def get_project_template():
	if not daffy.db.exists('Project Template', 'Test Project Template'):
		daffy.get_doc(dict(
			doctype = 'Project Template',
			name = 'Test Project Template',
			tasks = [
				dict(subject='Task 1', description='Task 1 description',
					start=0, duration=3),
				dict(subject='Task 2', description='Task 2 description',
					start=0, duration=2),
				dict(subject='Task 3', description='Task 3 description',
					start=2, duration=4),
				dict(subject='Task 4', description='Task 4 description',
					start=3, duration=2),
			]
		)).insert()

	return daffy.get_doc('Project Template', 'Test Project Template')

def make_project_template(project_template_name, project_tasks=[]):
	if not daffy.db.exists('Project Template', project_template_name):
		daffy.get_doc(dict(
			doctype = 'Project Template',
			name = project_template_name,
			tasks = project_tasks or [
				dict(subject='Task 1', description='Task 1 description',
					start=0, duration=3),
				dict(subject='Task 2', description='Task 2 description',
					start=0, duration=2),
				dict(subject='Task 3', description='Task 3 description',
					start=2, duration=4),
				dict(subject='Task 4', description='Task 4 description',
					start=3, duration=2),
			]
		)).insert()

	return daffy.get_doc('Project Template', project_template_name)