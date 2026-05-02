# Copyright (c) 2015, Web Notes Technologies Pvt. Ltd. and Contributors
# MIT License. See license.txt

from __future__ import unicode_literals, absolute_import, print_function
import click
import daffy
from daffy.commands import pass_context, get_site

def call_command(cmd, context):
	return click.Context(cmd, obj=context).forward(cmd)

@click.command('make-demo')
@click.option('--site', help='site name')
@click.option('--domain', default='Manufacturing')
@click.option('--days', default=100,
	help='Run the demo for so many days. Default 100')
@click.option('--resume', default=False, is_flag=True,
	help='Continue running the demo for given days')
@click.option('--reinstall', default=False, is_flag=True,
	help='Reinstall site before demo')
@pass_context
def make_demo(context, site, domain='Manufacturing', days=100,
	resume=False, reinstall=False):
	"Reinstall site and setup demo"
	from daffy.commands.site import _reinstall
	from daffy.installer import install_app

	site = get_site(context)

	if resume:
		with daffy.init_site(site):
			daffy.connect()
			from accu360.demo import demo
			demo.simulate(days=days)
	else:
		if reinstall:
			_reinstall(site, yes=True)
		with daffy.init_site(site=site):
			daffy.connect()
			if not 'accu360' in daffy.get_installed_apps():
				install_app('accu360')

			# import needs site
			from accu360.demo import demo
			demo.make(domain, days)

commands = [
	make_demo
]