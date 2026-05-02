from __future__ import unicode_literals

import daffy, sys
import accu360
import daffy.utils
from accu360.demo.user import hr, sales, purchase, manufacturing, stock, accounts, projects, fixed_asset
from accu360.demo.user import education as edu
from accu360.demo.setup import education, manufacture, setup_data, healthcare, retail
"""
Make a demo

1. Start with a fresh account

bench --site demo.accu360.dev reinstall

2. Install Demo

bench --site demo.accu360.dev execute accu360.demo.demo.make

3. If Demo breaks, to continue

bench --site demo.accu360.dev execute accu360.demo.demo.simulate

"""

def make(domain='Manufacturing', days=100):
	daffy.flags.domain = domain
	daffy.flags.mute_emails = True
	setup_data.setup(domain)
	if domain== 'Manufacturing':
		manufacture.setup_data()
	elif domain == "Retail":
		retail.setup_data()
	elif domain== 'Education':
		education.setup_data()
	elif domain== 'Healthcare':
		healthcare.setup_data()

	site = daffy.local.site
	daffy.destroy()
	daffy.init(site)
	daffy.connect()

	simulate(domain, days)

def simulate(domain='Manufacturing', days=100):
	runs_for = daffy.flags.runs_for or days
	daffy.flags.company = accu360.get_default_company()
	daffy.flags.mute_emails = True

	if not daffy.flags.start_date:
		# start date = 100 days back
		daffy.flags.start_date = daffy.utils.add_days(daffy.utils.nowdate(),
			-1 * runs_for)

	current_date = daffy.utils.getdate(daffy.flags.start_date)

	# continue?
	demo_last_date = daffy.db.get_global('demo_last_date')
	if demo_last_date:
		current_date = daffy.utils.add_days(daffy.utils.getdate(demo_last_date), 1)

	# run till today
	if not runs_for:
		runs_for = daffy.utils.date_diff(daffy.utils.nowdate(), current_date)
		# runs_for = 100

	fixed_asset.work()
	for i in range(runs_for):
		sys.stdout.write("\rSimulating {0}: Day {1}".format(
			current_date.strftime("%Y-%m-%d"), i))
		sys.stdout.flush()
		daffy.flags.current_date = current_date
		if current_date.weekday() in (5, 6):
			current_date = daffy.utils.add_days(current_date, 1)
			continue
		try:
			hr.work()
			purchase.work()
			stock.work()
			accounts.work()
			projects.run_projects(current_date)
			sales.work(domain)
			# run_messages()

			if domain=='Manufacturing':
				manufacturing.work()
			elif domain=='Education':
				edu.work()

		except:
			daffy.db.set_global('demo_last_date', current_date)
			raise
		finally:
			current_date = daffy.utils.add_days(current_date, 1)
			daffy.db.commit()
