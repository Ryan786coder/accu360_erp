# Copyright (c) 2015,  Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy, accu360
import datetime, math

from daffy.utils import add_days, cint, cstr, flt, getdate, rounded, date_diff, money_in_words
from daffy.model.naming import make_autoname

from daffy import msgprint, _
from accu360.hr.doctype.payroll_entry.payroll_entry import get_start_end_dates
from accu360.hr.doctype.employee.employee import get_holiday_list_for_employee
from accu360.utilities.transaction_base import TransactionBase
from daffy.utils.background_jobs import enqueue
from accu360.hr.doctype.additional_salary.additional_salary import get_additional_salary_component
from accu360.hr.doctype.payroll_period.payroll_period import get_period_factor, get_payroll_period
from accu360.hr.doctype.employee_benefit_application.employee_benefit_application import get_benefit_component_amount
from accu360.hr.doctype.employee_benefit_claim.employee_benefit_claim import get_benefit_claim_amount, get_last_payroll_period_benefits

class SalarySlip(TransactionBase):
	def __init__(self, *args, **kwargs):
		super(SalarySlip, self).__init__(*args, **kwargs)
		self.series = 'Sal Slip/{0}/.#####'.format(self.employee)
		self.whitelisted_globals = {
			"int": int,
			"float": float,
			"long": int,
			"round": round,
			"date": datetime.date,
			"getdate": getdate
		}

	def autoname(self):
		self.name = make_autoname(self.series)

	def validate(self):
		self.no_professional_tax = daffy.db.get_value("Employee", self.employee, "no_professional_tax")
		self.get_month()
		self.get_date_of_joining()
		self.status = self.get_status()
		self.validate_dates()
		self.check_existing()
		if not self.salary_slip_based_on_timesheet:
			self.get_date_details()

		if not (len(self.get("earnings")) or len(self.get("deductions"))):
			# get details from salary structure
			self.get_emp_and_leave_details()
		else:
			self.get_leave_details(lwp = self.leave_without_pay)

		self.get_leave_details()

		self.calculate_net_pay()
		self.professional_tax_setting()
		self.calculate_net_pay_for_p_tax()


		company_currency = accu360.get_company_currency(self.company)
		total = self.net_pay if self.is_rounding_total_disabled() else self.rounded_total
		self.total_in_words = money_in_words(total, company_currency)

		if daffy.db.get_single_value("HR Settings", "max_working_hours_against_timesheet"):
			max_working_hours = daffy.db.get_single_value("HR Settings", "max_working_hours_against_timesheet")
			if self.salary_slip_based_on_timesheet and (self.total_working_hours > int(max_working_hours)):
				daffy.msgprint(_("Total working hours should not be greater than max working hours {0}").
								format(max_working_hours), alert=True)

	def get_lwp_details_custom(self):
		# Bug - Counts Half Day as Full day - soln (union)
		lwp_ = daffy.db.sql("""select count(leave_type) from `tabAttendance` where leave_type in
				(select name from `tabLeave Type` where is_lwp=1) and employee=%s and attendance_date
				between %s and %s""",(self.employee, self.start_date, self.end_date), as_dict=1)
		if lwp_:
			if self.leave_without_pay != lwp_[0]['count(leave_type)']:
				leave_without_pay = lwp_[0]['count(leave_type)']
				return leave_without_pay if leave_without_pay else 0
				
		return 0


	def professional_tax_setting(self):
		doc_name = daffy.db.sql("select name from `tabProfessional Tax Settings` order by creation desc", as_dict=1)
		if doc_name and not self.no_professional_tax:
			doc = daffy.get_doc("Professional Tax Settings", doc_name[0].name)
			temp_gross = float(self.gross_pay)
			p_tax = 0
			flag = 0
			for i in doc.professional_tax_items:
				if i.starting_salary:
					if temp_gross >= i.starting_salary:
						if i.maximum_salary:
							if temp_gross <= i.maximum_salary:
								p_tax = i.professional_tax
						else:
							p_tax = i.professional_tax

			if p_tax:
				for i in self.deductions:
					if i.salary_component == doc.salary_component:
						i.amount = p_tax
						flag = 1

				if not flag:
					row = self.append('deductions', {})
					row.salary_component = doc.salary_component
					row.amount = p_tax

	def calculate_net_pay_for_p_tax(self):
		self.gross_pay = self.get_component_totals("earnings")
		self.total_deduction = self.get_component_totals("deductions")
		self.net_pay = flt(self.gross_pay) - (flt(self.total_deduction) + flt(self.total_loan_repayment))
		self.rounded_total = rounded(self.net_pay)



	
	# ----------------------- Over Time Pay Calculation ----------------------------
	
	def before_save(self):
		self.calculate_over_time_pay()

	def get_total_ot_hours(self):
		return daffy.db.sql("select sum(actual_ot_hours) from `tabAttendance` where attendance_date between %s and %s and employee=%s", (self.start_date, self.end_date, self.employee), as_dict=1)

	def get_base_amount(self):
		return daffy.db.sql("select base from `tabSalary Structure Assignment` where employee=%s and docstatus=1 and from_date <= curdate() order by from_date desc limit 1;", (self.employee), as_dict=1)
		
	def calculate_over_time_pay(self):
		if daffy.db.get_value('Employee', self.employee, 'enable_ot'):
			if daffy.db.get_value('Employee', self.employee, 'enable_hourly_rate'):
				hourly_rate = daffy.db.get_value('Employee', self.employee, 'ot_hourly_rate')
				if hourly_rate > 0:
					self.calculate_over_time_hourly_rate(hourly_rate)
			else:
				self.calculate_over_time_gross_pay()


	def add_over_time_component(self, amount, hourly_rate):
		flag = 0
		for i in self.get('earnings'):
			if i.salary_component == 'Overtime':
				flag = 1

		if not flag:
			row = self.append('earnings', {})
			row.salary_component = 'Overtime'
			row.amount = amount
		self.hourly_rate = hourly_rate
				
	def calculate_over_time_gross_pay(self):
		base = self.get_base_amount()
		total_work_hours = self.get_total_ot_hours()
		if total_work_hours:
			total_ot = total_work_hours[0]['sum(actual_ot_hours)']
			if base:
				base_amount = base[0]['base']
				shift_type = daffy.db.sql("select shift_type from `tabShift Assignment` where employee=%s", (self.employee), as_dict=1)

				if shift_type:
					shift_type = shift_type[0]['shift_type']
					shift_timing = daffy.db.sql("select start_time, end_time from `tabShift Type` where name=%s", (shift_type), as_dict=1)
					if shift_timing:
						duty = (shift_timing[0]['end_time'] - shift_timing[0]['start_time']).total_seconds()/3600
						no_of_days = int(date_diff(self.end_date, self.start_date))
						hourly_rate = base_amount/((no_of_days+1)*duty)
						if total_ot and hourly_rate:
							amount = round(total_ot*hourly_rate, 2)
						else:
							amount = 0
						self.add_over_time_component(amount, hourly_rate)

	def calculate_over_time_hourly_rate(self, hourly_rate):
		total_work_hours = self.get_total_ot_hours()
		if total_work_hours:
			total_ot = total_work_hours[0]['sum(actual_ot_hours)']
			if total_ot and hourly_rate:
				amount = round(total_ot*hourly_rate, 2)
			else:
				amount = 0
			self.add_over_time_component(amount, hourly_rate)
	#-------------------------------------------------------------------------------------------------------------------------------

	def before_submit(self):
		self.set_ytd_salary_detail()


	def set_ytd_salary_detail(self):
		starting_date = str(datetime.datetime.strptime(str(self.start_date), "%Y-%m-%d").year)+"-01-01"
		''' calculating YTD for earnings '''
		basic = daffy.db.sql("select a.start_date, b.salary_component, b.amount from `tabSalary Slip` a join `tabSalary Detail` b  on a.name=b.parent where b.parentfield='earnings' and a.employee=%s and b.do_not_include_in_total = 0 and a.start_date between %s and %s",(self.employee, starting_date, self.start_date), as_dict=True)
		for i in self.get('earnings'):
			for j in basic:
				if i.salary_component == j.salary_component:
					i.ytd =  float(i.ytd) + float(j.amount)


		''' calculating YTD for Deductions '''
		basic = daffy.db.sql("select a.start_date, b.salary_component, b.amount from `tabSalary Slip` a join `tabSalary Detail` b  on a.name=b.parent where b.parentfield='deductions' and a.employee=%s and b.do_not_include_in_total = 0 and a.start_date between %s and %s",(self.employee, starting_date, self.start_date), as_dict=True)
		for i in self.get('deductions'):
			for j in basic:
				if i.salary_component == j.salary_component:
					i.ytd =  float(i.ytd) + float(j.amount)

		# Employee data fetch
		emp_data = daffy.db.sql("select date_of_birth, date_of_joining, bank_branch, aadhaar_number, pan_number, ifsc_code, uan_number, pf_number, esic_number, gross_salary  from `tabEmployee` where name=%s", (self.employee), as_dict=True)

		for emp in emp_data:
			self.dob = emp.date_of_birth
			self.company_doj = emp.date_of_joining
			self.bank_branch_name = emp.bank_branch
			self.adharno = emp.aadhaar_number
			self.pan_no = emp.pan_number
			self.ifsc_code = emp.ifsc_code
			self.uan_no = emp.uan_number
			self.pf_axccount_no = emp.pf_number
			self.esic_no = emp.esic_number
			self.gross_salary = emp.gross_salary


	def on_submit(self):
		self.db_set("payment_status", "Unpaid")
		if self.net_pay < 0:
			daffy.throw(_("Net Pay cannot be less than 0"))
		else:
			self.update_loans()
			self.set_status()
			self.update_status(self.name)
			self.update_salary_slip_in_additional_salary()
			if (daffy.db.get_single_value("HR Settings", "email_salary_slip_to_employee")) and not daffy.flags.via_payroll_entry:
				self.email_salary_slip()

	def get_month(self):
		starting_date = datetime.datetime.strptime(str(self.start_date), "%Y-%m-%d")
		month = starting_date.strftime("%B")
		self.month_name = month

	def get_date_of_joining(self):
		doj = daffy.db.get_value("Employee", self.employee, "date_of_joining")
		self.date_of_joining = doj

	def get_gross_salary(self):
		gs = daffy.db.get_value("Employee", self.employee, "gross_salary")
		self.gross_salary = gs

	def get_salary_slip_year(self):
             return getdate(self.start_date).year


	def on_cancel(self):
		self.update_loans_cancel()
		self.set_status()
		self.update_status()
		self.update_salary_slip_in_additional_salary()

		self.cancel_journal_entry()

	def cancel_journal_entry(self):
		if self.journal_entry:
			je = daffy.get_doc('Journal Entry', self.journal_entry)	
			je.run_method('on_cancel')
			daffy.db.sql("update `tabJournal Entry` set docstatus=2 where name=%s",(self.journal_entry))
			daffy.msgprint("""Linked Journal Entry cancelled, kindly cancel & delete all 
					salary slips linked with Payroll Entry <b>{0}</b>""".format(self.payroll_entry))
			
	def delete_journal_entry(self):
		if self.journal_entry:
			temp = self.journal_entry
			daffy.db.sql("update `tabSalary Slip` set journal_entry='' where name=%s", (self.name))
			daffy.delete_doc("Journal Entry", temp)
		
	def on_trash(self):
		from daffy.model.naming import revert_series_if_last
		revert_series_if_last(self.series, self.name)

		self.delete_journal_entry()

	def get_status(self):
		if self.docstatus == 0:
			status = "Draft"
		elif self.docstatus == 1:
			status = "Submitted"
		elif self.docstatus == 2:
			status = "Cancelled"
		return status

	def validate_dates(self):
		if date_diff(self.end_date, self.start_date) < 0:
			daffy.throw(_("To date cannot be before From date"))

	def is_rounding_total_disabled(self):
		return cint(daffy.db.get_single_value("HR Settings", "disable_rounded_total"))


	def check_existing(self):
		if not self.salary_slip_based_on_timesheet:
			ret_exist = daffy.db.sql("""select name from `tabSalary Slip`
						where start_date = %s and end_date = %s and docstatus != 2
						and employee = %s and name != %s""",
						(self.start_date, self.end_date, self.employee, self.name))
			if ret_exist:
				self.employee = ''
				daffy.throw(_("Salary Slip of employee {0} already created for this period").format(self.employee))
		else:
			for data in self.timesheets:
				if daffy.db.get_value('Timesheet', data.time_sheet, 'status') == 'Payrolled':
					daffy.throw(_("Salary Slip of employee {0} already created for time sheet {1}").format(self.employee, data.time_sheet))

	def get_date_details(self):
		if not self.end_date:
			date_details = get_start_end_dates(self.payroll_frequency, self.start_date or self.posting_date)
			self.start_date = date_details.start_date
			self.end_date = date_details.end_date

	def get_emp_and_leave_details(self):
		'''First time, load all the components from salary structure'''
		if self.employee:
			self.set("earnings", [])
			self.set("deductions", [])

			if not self.salary_slip_based_on_timesheet:
				self.get_date_details()
			self.validate_dates()
			joining_date, relieving_date = daffy.get_cached_value("Employee", self.employee,
				["date_of_joining", "relieving_date"])

			self.get_leave_details(joining_date, relieving_date)
			struct = self.check_sal_struct(joining_date, relieving_date)

			if struct:
				self._salary_structure_doc = daffy.get_doc('Salary Structure', struct)
				self.salary_slip_based_on_timesheet = self._salary_structure_doc.salary_slip_based_on_timesheet or 0
				self.set_time_sheet()
				self.pull_sal_struct()

	def set_time_sheet(self):
		if self.salary_slip_based_on_timesheet:
			self.set("timesheets", [])
			timesheets = daffy.db.sql(""" select * from `tabTimesheet` where employee = %(employee)s and start_date BETWEEN %(start_date)s AND %(end_date)s and (status = 'Submitted' or
				status = 'Billed')""", {'employee': self.employee, 'start_date': self.start_date, 'end_date': self.end_date}, as_dict=1)

			for data in timesheets:
				self.append('timesheets', {
					'time_sheet': data.name,
					'working_hours': data.total_hours
				})

	def check_sal_struct(self, joining_date, relieving_date):
		cond = """and sa.employee=%(employee)s and (sa.from_date <= %(start_date)s or
				sa.from_date <= %(end_date)s or sa.from_date <= %(joining_date)s)"""
		if self.payroll_frequency:
			cond += """and ss.payroll_frequency = '%(payroll_frequency)s'""" % {"payroll_frequency": self.payroll_frequency}

		st_name = daffy.db.sql("""
			select sa.salary_structure
			from `tabSalary Structure Assignment` sa join `tabSalary Structure` ss
			where sa.salary_structure=ss.name
				and sa.docstatus = 1 and ss.docstatus = 1 and ss.is_active ='Yes' %s
			order by sa.from_date desc
			limit 1
		""" %cond, {'employee': self.employee, 'start_date': self.start_date,
			'end_date': self.end_date, 'joining_date': joining_date})

		if st_name:
			self.salary_structure = st_name[0][0]
			return self.salary_structure

		else:
			self.salary_structure = None
			daffy.msgprint(_("No active or default Salary Structure found for employee {0} for the given dates")
				.format(self.employee), title=_('Salary Structure Missing'))

	def pull_sal_struct(self):
		from accu360.hr.doctype.salary_structure.salary_structure import make_salary_slip

		if self.salary_slip_based_on_timesheet:
			self.salary_structure = self._salary_structure_doc.name
			self.hour_rate = self._salary_structure_doc.hour_rate
			self.total_working_hours = sum([d.working_hours or 0.0 for d in self.timesheets]) or 0.0
			wages_amount = self.hour_rate * self.total_working_hours

			self.add_earning_for_hourly_wages(self, self._salary_structure_doc.salary_component, wages_amount)

		make_salary_slip(self._salary_structure_doc.name, self)

	def get_leave_details(self, joining_date=None, relieving_date=None, lwp=None, for_preview=0):
		if not joining_date:
			joining_date, relieving_date = daffy.get_cached_value("Employee", self.employee,
				["date_of_joining", "relieving_date"])

		working_days = date_diff(self.end_date, self.start_date) + 1
		if for_preview:
			self.total_working_days = working_days
			self.payment_days = working_days
			return

		holidays = self.get_holidays_for_employee(self.start_date, self.end_date)
		actual_lwp = self.calculate_lwp(holidays, working_days) #self.get_lwp_details_custom()
		if not cint(daffy.db.get_value("HR Settings", None, "include_holidays_in_total_working_days")):
			working_days -= len(holidays)
			if working_days < 0:
				daffy.throw(_("There are more holidays than working days this month."))


		self.total_working_days = working_days
		self.leave_without_pay = actual_lwp

		payment_days = flt(self.get_payment_days(joining_date, relieving_date)) - flt(self.leave_without_pay)
		self.payment_days = payment_days > 0 and payment_days or 0

	def get_payment_days(self, joining_date, relieving_date):
		start_date = getdate(self.start_date)
		if joining_date:
			if getdate(self.start_date) <= joining_date <= getdate(self.end_date):
				start_date = joining_date
			elif joining_date > getdate(self.end_date):
				return

		end_date = getdate(self.end_date)
		if relieving_date:
			if getdate(self.start_date) <= relieving_date <= getdate(self.end_date):
				end_date = relieving_date
			elif relieving_date < getdate(self.start_date):
				daffy.throw(_("Employee relieved on {0} must be set as 'Left'")
					.format(relieving_date))

		payment_days = date_diff(end_date, start_date) + 1

		if not cint(daffy.db.get_value("HR Settings", None, "include_holidays_in_total_working_days")):
			holidays = self.get_holidays_for_employee(start_date, end_date)
			payment_days -= len(holidays)
		return payment_days

	def get_holidays_for_employee(self, start_date, end_date):
		holiday_list = get_holiday_list_for_employee(self.employee)
		holidays = daffy.db.sql_list('''select holiday_date from `tabHoliday`
			where
				parent=%(holiday_list)s
				and holiday_date >= %(start_date)s
				and holiday_date <= %(end_date)s''', {
					"holiday_list": holiday_list,
					"start_date": start_date,
					"end_date": end_date
				})

		holidays = [cstr(i) for i in holidays]

		return holidays

	def calculate_lwp(self, holidays, working_days):
		lwp = 0
		holidays = "','".join(holidays)
		for d in range(working_days):
			dt = add_days(cstr(getdate(self.start_date)), d)
			leave = daffy.db.sql("""
				SELECT t1.name,
					CASE WHEN t1.half_day_date = %(dt)s or t1.to_date = t1.from_date
					THEN t1.half_day else 0 END
				FROM `tabLeave Application` t1, `tabLeave Type` t2
				WHERE t2.name = t1.leave_type
				AND t2.is_lwp = 1
				AND t1.docstatus = 1
				AND t1.employee = %(employee)s
				AND CASE WHEN t2.include_holiday != 1 THEN %(dt)s not in ('{0}') and %(dt)s between from_date and to_date and ifnull(t1.salary_slip, '') = ''
				WHEN t2.include_holiday THEN %(dt)s between from_date and to_date and ifnull(t1.salary_slip, '') = ''
				END
				""".format(holidays), {"employee": self.employee, "dt": dt})

			if leave:
				lwp = cint(leave[0][1]) and (lwp + 0.5) or (lwp + 1)
		return lwp

	def add_earning_for_hourly_wages(self, doc, salary_component, amount):
		row_exists = False
		for row in doc.earnings:
			if row.salary_component == salary_component:
				row.amount = amount
				row_exists = True
				break

		if not row_exists:
			wages_row = {
				"salary_component": salary_component,
				"abbr": daffy.db.get_value("Salary Component", salary_component, "salary_component_abbr"),
				"amount": self.hour_rate * self.total_working_hours,
				"default_amount": 0.0,
				"additional_amount": 0.0
			}
			doc.append('earnings', wages_row)

	def calculate_net_pay(self):
		if self.salary_structure:
			self.calculate_component_amounts("earnings")
		self.gross_pay = self.get_component_totals("earnings", depends_on_payment_days=1)

		if self.salary_structure:
			self.calculate_component_amounts("deductions")
		
		self.set_loan_repayment()
		self.set_component_amounts_based_on_payment_days()
		self.set_net_pay()
	
	def set_net_pay(self):
		self.total_deduction = self.get_component_totals("deductions")
		self.net_pay = flt(self.gross_pay) - (flt(self.total_deduction) + flt(self.total_loan_repayment))
		self.rounded_total = rounded(self.net_pay)

	def calculate_component_amounts(self, component_type):
		if not getattr(self, '_salary_structure_doc', None):
			self._salary_structure_doc = daffy.get_doc('Salary Structure', self.salary_structure)

		payroll_period = get_payroll_period(self.start_date, self.end_date, self.company)

		self.add_structure_components(component_type)
		self.add_additional_salary_components(component_type)
		if component_type == "earnings":
			self.add_employee_benefits(payroll_period)
		else:
			self.add_tax_components(payroll_period)

	def add_structure_components(self, component_type):
		data = self.get_data_for_eval()
		for struct_row in self._salary_structure_doc.get(component_type):
			amount = self.eval_condition_and_formula(struct_row, data)
			if amount and struct_row.statistical_component == 0:
				self.update_component_row(struct_row, amount, component_type)

	def get_data_for_eval(self):
		'''Returns data for evaluating formula'''
		data = daffy._dict()

		data.update(daffy.get_doc("Salary Structure Assignment",
			{"employee": self.employee, "salary_structure": self.salary_structure}).as_dict())

		data.update(daffy.get_doc("Employee", self.employee).as_dict())
		data.update(self.as_dict())

		# set values for components
		salary_components = daffy.get_all("Salary Component", fields=["salary_component_abbr"])
		for sc in salary_components:
			data.setdefault(sc.salary_component_abbr, 0)

		for key in ('earnings', 'deductions'):
			for d in self.get(key):
				data[d.abbr] = d.amount

		return data

	def eval_condition_and_formula(self, d, data):
		try:
			condition = d.condition.strip().replace("\n", " ") if d.condition else None
			if condition:
				if not daffy.safe_eval(condition, self.whitelisted_globals, data):
					return None
			amount = d.amount
			if d.amount_based_on_formula:
				formula = d.formula.strip().replace("\n", " ") if d.formula else None
				if formula:
					amount = flt(daffy.safe_eval(formula, self.whitelisted_globals, data), d.precision("amount"))
			if amount:
				data[d.abbr] = amount

			return amount

		except NameError as err:
			daffy.throw(_("Name error: {0}".format(err)))
		except SyntaxError as err:
			daffy.throw(_("Syntax error in formula or condition: {0}".format(err)))
		except Exception as e:
			daffy.throw(_("Error in formula or condition: {0}".format(e)))
			raise

	def add_employee_benefits(self, payroll_period):
		for struct_row in self._salary_structure_doc.get("earnings"):
			if struct_row.is_flexible_benefit == 1:
				if daffy.db.get_value("Salary Component", struct_row.salary_component, "pay_against_benefit_claim") != 1:
					benefit_component_amount = get_benefit_component_amount(self.employee, self.start_date, self.end_date,
						struct_row.salary_component, self._salary_structure_doc, self.payroll_frequency, payroll_period)
					if benefit_component_amount:
						self.update_component_row(struct_row, benefit_component_amount, "earnings")
				else:
					benefit_claim_amount = get_benefit_claim_amount(self.employee, self.start_date, self.end_date, struct_row.salary_component)
					if benefit_claim_amount:
						self.update_component_row(struct_row, benefit_claim_amount, "earnings")

		self.adjust_benefits_in_last_payroll_period(payroll_period)

	def adjust_benefits_in_last_payroll_period(self, payroll_period):
		if payroll_period:
			if (getdate(payroll_period.end_date) <= getdate(self.end_date)):
				last_benefits = get_last_payroll_period_benefits(self.employee, self.start_date, self.end_date,
					payroll_period, self._salary_structure_doc)
				if last_benefits:
					for last_benefit in last_benefits:
						last_benefit = daffy._dict(last_benefit)
						amount = last_benefit.amount
						self.update_component_row(daffy._dict(last_benefit.struct_row), amount, "earnings")

	def add_additional_salary_components(self, component_type):
		additional_components = get_additional_salary_component(self.employee,
			self.start_date, self.end_date, component_type)
		if additional_components:
			for additional_component in additional_components:
				amount = additional_component.amount
				overwrite = additional_component.overwrite
				self.update_component_row(daffy._dict(additional_component.struct_row), amount,
					component_type, overwrite=overwrite)

	def add_tax_components(self, payroll_period):
		# Calculate variable_based_on_taxable_salary after all components updated in salary slip
		tax_components, other_deduction_components = [], []
		for d in self._salary_structure_doc.get("deductions"):
			if d.variable_based_on_taxable_salary == 1 and not d.formula and not flt(d.amount):
				tax_components.append(d.salary_component)
			else:
				other_deduction_components.append(d.salary_component)

		if not tax_components:
			tax_components = [d.name for d in daffy.get_all("Salary Component", filters={"variable_based_on_taxable_salary": 1})
				if d.name not in other_deduction_components]

		for d in tax_components:
			tax_amount = self.calculate_variable_based_on_taxable_salary(d, payroll_period)
			tax_row = self.get_salary_slip_row(d)
			self.update_component_row(tax_row, tax_amount, "deductions")

	def update_component_row(self, struct_row, amount, key, overwrite=1):
		component_row = None
		for d in self.get(key):
			if d.salary_component == struct_row.salary_component:
				component_row = d

		if not component_row:
			if amount:
				self.append(key, {
					'amount': amount,
					'default_amount': amount if not struct_row.get("is_additional_component") else 0,
					'depends_on_payment_days' : struct_row.depends_on_payment_days,
					'salary_component' : struct_row.salary_component,
					'abbr' : struct_row.abbr,
					'do_not_include_in_total' : struct_row.do_not_include_in_total,
					'is_tax_applicable': struct_row.is_tax_applicable,
					'is_flexible_benefit': struct_row.is_flexible_benefit,
					'variable_based_on_taxable_salary': struct_row.variable_based_on_taxable_salary,
					'deduct_full_tax_on_selected_payroll_date': struct_row.deduct_full_tax_on_selected_payroll_date,
					'additional_amount': amount if struct_row.get("is_additional_component") else 0,
					'exempted_from_income_tax': struct_row.exempted_from_income_tax
				})
		else:
			if struct_row.get("is_additional_component"):
				if overwrite:
					component_row.additional_amount = amount - component_row.get("default_amount", 0)
				else:
					component_row.additional_amount = amount

				if not overwrite and component_row.default_amount:
					amount += component_row.default_amount
			else:
				component_row.default_amount = amount

			component_row.amount = amount
			component_row.deduct_full_tax_on_selected_payroll_date = struct_row.deduct_full_tax_on_selected_payroll_date

	def calculate_variable_based_on_taxable_salary(self, tax_component, payroll_period):
		if not payroll_period:
			daffy.msgprint(_("Start and end dates not in a valid Payroll Period, cannot calculate {0}.")
				.format(tax_component))
			return

		# Deduct taxes forcefully for unsubmitted tax exemption proof and unclaimed benefits in the last period
		if payroll_period.end_date <= getdate(self.end_date):
			self.deduct_tax_for_unsubmitted_tax_exemption_proof = 1
			self.deduct_tax_for_unclaimed_employee_benefits = 1

		return self.calculate_variable_tax(payroll_period, tax_component)

	def calculate_variable_tax(self, payroll_period, tax_component):
		# get Tax slab from salary structure assignment for the employee and payroll period
		tax_slab = self.get_income_tax_slabs(payroll_period)

		# get remaining numbers of sub-period (period for which one salary is processed)
		remaining_sub_periods = get_period_factor(self.employee,
			self.start_date, self.end_date, self.payroll_frequency, payroll_period)[1]
		# get taxable_earnings, paid_taxes for previous period
		previous_taxable_earnings = self.get_taxable_earnings_for_prev_period(payroll_period.start_date,
			self.start_date, tax_slab.allow_tax_exemption)
		previous_total_paid_taxes = self.get_tax_paid_in_period(payroll_period.start_date, self.start_date, tax_component)

		# get taxable_earnings for current period (all days)
		current_taxable_earnings = self.get_taxable_earnings(tax_slab.allow_tax_exemption)
		future_structured_taxable_earnings = current_taxable_earnings.taxable_earnings * (math.ceil(remaining_sub_periods) - 1)

		# get taxable_earnings, addition_earnings for current actual payment days
		current_taxable_earnings_for_payment_days = self.get_taxable_earnings(tax_slab.allow_tax_exemption, based_on_payment_days=1)
		current_structured_taxable_earnings = current_taxable_earnings_for_payment_days.taxable_earnings
		current_additional_earnings = current_taxable_earnings_for_payment_days.additional_income
		current_additional_earnings_with_full_tax = current_taxable_earnings_for_payment_days.additional_income_with_full_tax

		# Get taxable unclaimed benefits
		unclaimed_taxable_benefits = 0
		if self.deduct_tax_for_unclaimed_employee_benefits:
			unclaimed_taxable_benefits = self.calculate_unclaimed_taxable_benefits(payroll_period)
			unclaimed_taxable_benefits += current_taxable_earnings_for_payment_days.flexi_benefits

		# Total exemption amount based on tax exemption declaration
		total_exemption_amount = self.get_total_exemption_amount(payroll_period, tax_slab)

		#Employee Other Incomes
		other_incomes = self.get_income_form_other_sources(payroll_period) or 0.0

		# Total taxable earnings including additional and other incomes
		total_taxable_earnings = previous_taxable_earnings + current_structured_taxable_earnings + future_structured_taxable_earnings \
			+ current_additional_earnings + other_incomes + unclaimed_taxable_benefits - total_exemption_amount
		
		
		# Total taxable earnings without additional earnings with full tax
		total_taxable_earnings_without_full_tax_addl_components = total_taxable_earnings - current_additional_earnings_with_full_tax
	
		# Structured tax amount
		total_structured_tax_amount = self.calculate_tax_by_tax_slab(
			total_taxable_earnings_without_full_tax_addl_components, tax_slab)
		current_structured_tax_amount = (total_structured_tax_amount - previous_total_paid_taxes) / remaining_sub_periods
		
			

		# Total taxable earnings with additional earnings with full tax
		full_tax_on_additional_earnings = 0.0
		if current_additional_earnings_with_full_tax:
			total_tax_amount = self.calculate_tax_by_tax_slab(total_taxable_earnings, tax_slab)
			full_tax_on_additional_earnings = total_tax_amount - total_structured_tax_amount

		current_tax_amount = current_structured_tax_amount + full_tax_on_additional_earnings
		if flt(current_tax_amount) < 0:
			current_tax_amount = 0

		return current_tax_amount

	def get_income_tax_slabs(self, payroll_period):
		income_tax_slab, ss_assignment_name = daffy.db.get_value("Salary Structure Assignment",
			{"employee": self.employee, "salary_structure": self.salary_structure, "docstatus": 1}, ["income_tax_slab", 'name'])

		if not income_tax_slab:
			daffy.throw(_("Income Tax Slab not set in Salary Structure Assignment: {0}").format(ss_assignment_name))

		income_tax_slab_doc = daffy.get_doc("Income Tax Slab", income_tax_slab)
		if income_tax_slab_doc.disabled:
			daffy.throw(_("Income Tax Slab: {0} is disabled").format(income_tax_slab))

		if getdate(income_tax_slab_doc.effective_from) > getdate(payroll_period.start_date):
			daffy.throw(_("Income Tax Slab must be effective on or before Payroll Period Start Date: {0}")
				.format(payroll_period.start_date))

		return income_tax_slab_doc


	def get_taxable_earnings_for_prev_period(self, start_date, end_date, allow_tax_exemption=False):
		taxable_earnings = daffy.db.sql("""
			select sum(sd.amount)
			from
				`tabSalary Detail` sd join `tabSalary Slip` ss on sd.parent=ss.name
			where 
				sd.parentfield='earnings'
				and sd.is_tax_applicable=1
				and is_flexible_benefit=0
				and ss.docstatus=1
				and ss.employee=%(employee)s
				and ss.start_date between %(from_date)s and %(to_date)s
				and ss.end_date between %(from_date)s and %(to_date)s
			""", {
				"employee": self.employee,
				"from_date": start_date,
				"to_date": end_date
			})
		taxable_earnings = flt(taxable_earnings[0][0]) if taxable_earnings else 0

		exempted_amount = 0
		if allow_tax_exemption:
			exempted_amount = daffy.db.sql("""
				select sum(sd.amount)
				from
					`tabSalary Detail` sd join `tabSalary Slip` ss on sd.parent=ss.name
				where
					sd.parentfield='deductions'
					and sd.exempted_from_income_tax=1
					and is_flexible_benefit=0
					and ss.docstatus=1
					and ss.employee=%(employee)s
					and ss.start_date between %(from_date)s and %(to_date)s
					and ss.end_date between %(from_date)s and %(to_date)s
				""", {
					"employee": self.employee,
					"from_date": start_date,
					"to_date": end_date
				})
			exempted_amount = flt(exempted_amount[0][0]) if exempted_amount else 0

		return taxable_earnings - exempted_amount

	def get_tax_paid_in_period(self, start_date, end_date, tax_component):
		# find total_tax_paid, tax paid for benefit, additional_salary
		total_tax_paid = flt(daffy.db.sql("""
			select
				sum(sd.amount)
			from
				`tabSalary Detail` sd join `tabSalary Slip` ss on sd.parent=ss.name
			where
				sd.parentfield='deductions'
				and sd.salary_component=%(salary_component)s
				and sd.variable_based_on_taxable_salary=1
				and ss.docstatus=1
				and ss.employee=%(employee)s
				and ss.start_date between %(from_date)s and %(to_date)s
				and ss.end_date between %(from_date)s and %(to_date)s
		""", {
			"salary_component": tax_component,
			"employee": self.employee,
			"from_date": start_date,
			"to_date": end_date
		})[0][0])

		return total_tax_paid

	def get_taxable_earnings(self, allow_tax_exemption=False, based_on_payment_days=0):
		joining_date, relieving_date = daffy.get_cached_value("Employee", self.employee,
			["date_of_joining", "relieving_date"])

		if not relieving_date:
			relieving_date = getdate(self.end_date)

		if not joining_date:
			daffy.throw(_("Please set the Date Of Joining for employee {0}").format(daffy.bold(self.employee_name)))

		taxable_earnings = 0
		additional_income = 0
		additional_income_with_full_tax = 0
		flexi_benefits = 0

		for earning in self.earnings:
			if based_on_payment_days:
				amount, additional_amount = self.get_amount_based_on_payment_days(earning, joining_date, relieving_date)
			else:
				amount, additional_amount = earning.amount, earning.additional_amount

			if earning.is_tax_applicable:
				if additional_amount:
					taxable_earnings += (amount - additional_amount)
					additional_income += additional_amount
					if earning.deduct_full_tax_on_selected_payroll_date:
						additional_income_with_full_tax += additional_amount
					continue

				if earning.is_flexible_benefit:
					flexi_benefits += amount
				else:
					taxable_earnings += amount

		if allow_tax_exemption:
			for ded in self.deductions:
				if ded.exempted_from_income_tax:
					amount = ded.amount
					if based_on_payment_days:
						amount = self.get_amount_based_on_payment_days(ded, joining_date, relieving_date)[0]
					taxable_earnings -= flt(amount)

		return daffy._dict({
			"taxable_earnings": taxable_earnings,
			"additional_income": additional_income,
			"additional_income_with_full_tax": additional_income_with_full_tax,
			"flexi_benefits": flexi_benefits
		})

	def get_amount_based_on_payment_days(self, row, joining_date, relieving_date):
		amount, additional_amount = row.amount, row.additional_amount
		if (self.salary_structure and
			cint(row.depends_on_payment_days) and cint(self.total_working_days) and
			(not self.salary_slip_based_on_timesheet or
				getdate(self.start_date) < joining_date or
				(relieving_date and getdate(self.end_date) > relieving_date)
			)):
			additional_amount = flt((flt(row.additional_amount) * flt(self.payment_days)
				/ cint(self.total_working_days)), row.precision("additional_amount"))
			amount = flt((flt(row.default_amount) * flt(self.payment_days)
				/ cint(self.total_working_days)), row.precision("amount")) + additional_amount

		elif not self.payment_days and not self.salary_slip_based_on_timesheet and cint(row.depends_on_payment_days):
			amount, additional_amount = 0, 0
		elif not row.amount:
			amount = flt(row.default_amount) + flt(row.additional_amount)

		# apply rounding
		if daffy.get_cached_value("Salary Component", row.salary_component, "round_to_the_nearest_integer"):
			amount, additional_amount = rounded(amount), rounded(additional_amount)

		return amount, additional_amount

	def calculate_unclaimed_taxable_benefits(self, payroll_period):
		# get total sum of benefits paid
		total_benefits_paid = flt(daffy.db.sql("""
			select sum(sd.amount)
			from `tabSalary Detail` sd join `tabSalary Slip` ss on sd.parent=ss.name
			where
				sd.parentfield='earnings'
				and sd.is_tax_applicable=1
				and is_flexible_benefit=1
				and ss.docstatus=1
				and ss.employee=%(employee)s
				and ss.start_date between %(start_date)s and %(end_date)s
				and ss.end_date between %(start_date)s and %(end_date)s
		""", {
			"employee": self.employee,
			"start_date": payroll_period.start_date,
			"end_date": self.start_date
		})[0][0])

		# get total benefits claimed
		total_benefits_claimed = flt(daffy.db.sql("""
			select sum(claimed_amount)
			from `tabEmployee Benefit Claim`
			where
				docstatus=1
				and employee=%s
				and claim_date between %s and %s
		""", (self.employee, payroll_period.start_date, self.end_date))[0][0])

		return total_benefits_paid - total_benefits_claimed

	def get_total_exemption_amount(self, payroll_period, tax_slab):
		total_exemption_amount = 0
		if tax_slab.allow_tax_exemption:
			if self.deduct_tax_for_unsubmitted_tax_exemption_proof:
				exemption_proof = daffy.db.get_value("Employee Tax Exemption Proof Submission",
					{"employee": self.employee, "payroll_period": payroll_period.name, "docstatus": 1},
					["exemption_amount"])
				if exemption_proof:
					total_exemption_amount = exemption_proof
			else:
				declaration = daffy.db.get_value("Employee Tax Exemption Declaration",
					{"employee": self.employee, "payroll_period": payroll_period.name, "docstatus": 1},
					["total_exemption_amount"])
				if declaration:
					total_exemption_amount = declaration
			

			total_exemption_amount += flt(tax_slab.standard_tax_exemption_amount)

		return total_exemption_amount

	def get_income_form_other_sources(self, payroll_period):
		return daffy.get_all("Employee Other Income",
			filters={
				"employee": self.employee,
				"payroll_period": payroll_period.name,
				"company": self.company,
				"docstatus": 1
			},
			fields="SUM(amount) as total_amount"
		)[0].total_amount

	def calculate_tax_by_tax_slab(self, annual_taxable_earning, tax_slab):
		data = self.get_data_for_eval()
		data.update({"annual_taxable_earning": annual_taxable_earning})
		tax_amount = 0
		for slab in tax_slab.slabs:
			if slab.condition and not self.eval_tax_slab_condition(slab.condition, data):
				continue
			if not slab.to_amount and annual_taxable_earning >= slab.from_amount:
				tax_amount += (annual_taxable_earning - slab.from_amount + 1) * slab.percent_deduction *.01
				continue
			if annual_taxable_earning >= slab.from_amount and annual_taxable_earning < slab.to_amount:
				tax_amount += (annual_taxable_earning - slab.from_amount + 1) * slab.percent_deduction *.01
			elif annual_taxable_earning >= slab.from_amount and annual_taxable_earning >= slab.to_amount:
				tax_amount += (slab.to_amount - slab.from_amount + 1) * slab.percent_deduction * .01

		# other taxes and charges on income tax
		for d in tax_slab.other_taxes_and_charges:
			if flt(d.min_taxable_income) and flt(d.min_taxable_income) > annual_taxable_earning:
				continue

			if flt(d.max_taxable_income) and flt(d.max_taxable_income) < annual_taxable_earning:
				continue
			
			tax_amount += tax_amount * flt(d.percent) / 100

		return tax_amount

	def eval_tax_slab_condition(self, condition, data):
		try:
			condition = condition.strip()
			if condition:
				return daffy.safe_eval(condition, self.whitelisted_globals, data)
		except NameError as err:
			daffy.throw(_("Name error: {0}".format(err)))
		except SyntaxError as err:
			daffy.throw(_("Syntax error in condition: {0}".format(err)))
		except Exception as e:
			daffy.throw(_("Error in formula or condition: {0}".format(e)))
			raise

	def get_salary_slip_row(self, salary_component):
		component = daffy.get_doc("Salary Component", salary_component)
		# Data for update_component_row
		struct_row = daffy._dict()
		struct_row['depends_on_payment_days'] = component.depends_on_payment_days
		struct_row['salary_component'] = component.name
		struct_row['abbr'] = component.salary_component_abbr
		struct_row['do_not_include_in_total'] = component.do_not_include_in_total
		struct_row['is_tax_applicable'] = component.is_tax_applicable
		struct_row['is_flexible_benefit'] = component.is_flexible_benefit
		struct_row['variable_based_on_taxable_salary'] = component.variable_based_on_taxable_salary
		return struct_row

	def get_component_totals(self, component_type, depends_on_payment_days=0):
		joining_date, relieving_date = daffy.get_cached_value("Employee", self.employee,
			["date_of_joining", "relieving_date"])

		total = 0.0
		for d in self.get(component_type):
			if not d.do_not_include_in_total:
				if depends_on_payment_days:
					amount = self.get_amount_based_on_payment_days(d, joining_date, relieving_date)[0]
				else:
					amount = flt(d.amount, d.precision("amount"))
				total += amount
		return total

	def set_component_amounts_based_on_payment_days(self):
		joining_date, relieving_date = daffy.get_cached_value("Employee", self.employee,
			["date_of_joining", "relieving_date"])

		if not relieving_date:
			relieving_date = getdate(self.end_date)

		if not joining_date:
			daffy.throw(_("Please set the Date Of Joining for employee {0}").format(daffy.bold(self.employee_name)))

		for component_type in ("earnings", "deductions"):
			for d in self.get(component_type):
				d.amount = flt(self.get_amount_based_on_payment_days(d, joining_date, relieving_date)[0], d.precision("amount"))

	def set_loan_repayment(self):
		self.set('loans', [])
		self.total_loan_repayment = 0
		self.total_interest_amount = 0
		self.total_principal_amount = 0
		self.get_employee_loan_details()
		for loan in self.emp_loan_data:
			data = daffy.db.sql("""select applicant, name, loan_account, interest_income_account from `tabLoan`
					where applicant=%s and name=%s""",(loan.employee, loan.loan_id),as_dict=1 )

			principal_amount = rounded(loan.repayment_amount - loan.interest_amount) if rounded(loan.repayment_amount - loan.interest_amount) > 0 else 0
			interest_amount = rounded(loan.interest_amount) if principal_amount > 0 else 0

			self.append('loans', {
				'loan': loan.loan_id,
				'total_payment': loan.repayment_amount,
				'interest_amount': interest_amount,
				'principal_amount': principal_amount,
				'loan_account': data[0].loan_account,
				'interest_income_account': data[0].interest_income_account
			})
			self.total_interest_amount += interest_amount
			self.total_principal_amount += principal_amount
			self.total_loan_repayment += principal_amount + interest_amount



	def get_employee_loan_details(self):
		self.set('emp_loan_data', [])
		loan_details = 0
		processed = 0
		loan = daffy.db.sql("""select emp, emp_name, repayment_amount, flex_amount,
				loan_amount, loan_id, rate_of_interest from `tabPayroll Loan Details`
				where emp = %s and parent=%s""", (self.employee, self.payroll_entry), as_dict=1)

		for i in loan:
			loan_details = daffy.db.sql("""select * from `tabFlexible Loan`
						where loan_id = %s and posting_date != %s order by creation desc limit 1
						""", (i.loan_id, self.start_date), as_dict=1)

			if loan_details:
				for el in loan_details:
					if el.status == "Open":
						row = self.append('emp_loan_data', {})
						row.status = "Open"
						row.posting_date = self.start_date
						row.loan_id = el.loan_id
						row.employee = el.employee
						row.employee_name = el.employee_name
						row.loan_amount = rounded(el.loan_amount)
						row.repayment_amount = rounded(i.flex_amount)
						# ------- If Loan with Interest -----
						if i.rate_of_interest:
							row.interest_amount = rounded((el.balance_amount * (i.rate_of_interest/100)) / 12)
							bal_and_interest = rounded((el.balance_amount + row.interest_amount))
							# ------- If balance + interest less than repayment amount -----
							if bal_and_interest <= row.repayment_amount:
								row.repayment_amount = bal_and_interest
								row.balance_amount = 0
								row.loan_balance = 0
								row.status = "Paid"
								row.principal_amount = rounded(row.repayment_amount - row.interest_amount)
							else:
								row.balance_amount = rounded(bal_and_interest - row.repayment_amount)
								row.loan_balance = rounded(row.balance_amount + ((row.balance_amount * (i.rate_of_interest/100)) / 12))
	
								if row.repayment_amount < row.interest_amount:
									row.principal_amount = 0
								else:
									row.principal_amount = rounded(row.repayment_amount - row.interest_amount)
						# ------- If Loan without Interest -----
						else:
							if el.balance_amount <= row.repayment_amount:
								row.repayment_amount = el.balance_amount
								row.balance_amount = 0
								row.loan_balance = 0
								row.interest_amount = 0
								row.status = "Paid"
								row.principal_amount = rounded(row.repayment_amount)
							else:
								row.interest_amount = 0
								row.balance_amount = rounded(el.balance_amount - row.repayment_amount)
								row.loan_balance = row.balance_amount
								row.principal_amount = row.repayment_amount
								
			else:	
				self.first_entry_of_loan(loan, i)

	def first_entry_of_loan(self, loan, i):
		"""  ===============================  First Payroll Entry  =============================== """
		for el in loan:
			if el.loan_id == i.loan_id:
				row = self.append('emp_loan_data', {})
				row.status = "Open"
				row.posting_date = self.start_date 
				row.loan_id = el.loan_id
				row.employee = el.emp
				row.employee_name = el.emp_name
				row.loan_amount = rounded(el.loan_amount)
				row.repayment_amount = rounded(el.flex_amount)

				if i.rate_of_interest:
					interest_amount = rounded((el.loan_amount * (el.rate_of_interest/100)) / 12)
					row.interest_amount = interest_amount
					row.principal_amount = rounded(row.repayment_amount - row.interest_amount)
	
					if (el.loan_amount + interest_amount) <= el.flex_amount:
						row.repayment_amount = rounded((el.loan_amount + interest_amount))
						row.balance_amount = 0
						row.loan_balance = 0
					else:
						row.balance_amount = rounded(( el.loan_amount + interest_amount) - el.flex_amount)
						row.loan_balance = rounded(row.balance_amount + ((row.balance_amount * (el.rate_of_interest/100)) / 12))

					if row.balance_amount == 0:
						row.status = "Paid"
				else:
					if row.loan_amount <= row.repayment_amount:
						row.repayment_amount = row.loan_amount
						row.balance_amount = 0
						row.loan_balance = 0
						row.interest_amount = 0
						row.status = "Paid"
						row.principal_amount = rounded(row.repayment_amount)
					else:
						row.interest_amount = 0
						row.balance_amount = rounded(row.loan_amount - row.repayment_amount)
						row.loan_balance = rounded(row.balance_amount)
						row.principal_amount = rounded(row.repayment_amount)

	def get_loan_details(self):
		return daffy.db.sql("""select rps.principal_amount,
				rps.name as repayment_name, rps.interest_amount, l.name,
				rps.total_payment, l.loan_account, l.interest_income_account
			from
				`tabRepayment Schedule` as rps, `tabLoan` as l
			where
				l.name = rps.parent and rps.payment_date between %s and %s and
				l.repay_from_salary = 1 and l.docstatus = 1 and l.applicant = %s""",
			(self.start_date, self.end_date, self.employee), as_dict=True) or []

	def update_salary_slip_in_additional_salary(self):
		salary_slip = self.name if self.docstatus==1 else None
		daffy.db.sql("""
			update `tabAdditional Salary` set salary_slip=%s
			where employee=%s and payroll_date between %s and %s and docstatus=1
		""", (salary_slip, self.employee, self.start_date, self.end_date))

	def email_salary_slip(self):
		receiver = daffy.db.get_value("Employee", self.employee, "prefered_email")
		hr_settings = daffy.get_single("HR Settings")
		message = "Please see attachment"
		password = None
		if hr_settings.encrypt_salary_slips_in_emails:
			password = generate_password_for_pdf(hr_settings.password_policy, self.employee)
			message += """<br>Note: Your salary slip is password protected,
				the password to unlock the PDF is of the format {0}. """.format(hr_settings.password_policy)

		if receiver:
			email_args = {
				"recipients": [receiver],
				"message": _(message),
				"subject": 'Salary Slip - from {0} to {1}'.format(self.start_date, self.end_date),
				"attachments": [daffy.attach_print(self.doctype, self.name, file_name=self.name, password=password)],
				"reference_doctype": self.doctype,
				"reference_name": self.name
				}
			if not daffy.flags.in_test:
				enqueue(method=daffy.sendmail, queue='short', timeout=300, is_async=True, **email_args)
			else:
				daffy.sendmail(**email_args)
		else:
			msgprint(_("{0}: Employee email not found, hence email not sent").format(self.employee_name))

	def update_status(self, salary_slip=None):
		for data in self.timesheets:
			if data.time_sheet:
				timesheet = daffy.get_doc('Timesheet', data.time_sheet)
				timesheet.salary_slip = salary_slip
				timesheet.flags.ignore_validate_update_after_submit = True
				timesheet.set_status()
				timesheet.save()

	def update_loans(self):
		for loan in self.loans:
			doc = daffy.get_doc("Loan", loan.loan)
			#daffy.db.set_value("Loan", loan.loan, "total_interest_payable", doc.total_interest_payable-loan.interest_amount)
			daffy.db.set_value("Loan", loan.loan, "total_amount_paid", doc.total_amount_paid+rounded(loan.total_payment))
			doc.reload()
			doc.make_repayment_schedule_for_flexible_loan()			
			doc.reload()
			doc.set_status()

	def update_loans_cancel(self):
		for loan in self.loans:
			doc = daffy.get_doc("Loan", loan.loan)
			doc.make_repayment_schedule_for_flexible_loan()
			#daffy.db.set_value("Loan", loan.loan, "total_interest_payable", doc.total_interest_payable+loan.interest_amount)
			daffy.db.set_value("Loan", loan.loan, "total_amount_paid", doc.total_amount_paid-rounded(loan.total_payment))
			doc.reload()
			doc.make_repayment_schedule_for_flexible_loan()			
			doc.reload()
			doc.set_status()


	def set_status(self, status=None):
		'''Get and update status'''
		if not status:
			status = self.get_status()
		self.db_set("status", status)


	def process_salary_structure(self, for_preview=0):
		'''Calculate salary after salary structure details have been updated'''
		if not self.salary_slip_based_on_timesheet:
			self.get_date_details()
		self.pull_emp_details()
		self.get_leave_details(for_preview=for_preview)
		self.calculate_net_pay()

	def pull_emp_details(self):
		emp = daffy.db.get_value("Employee", self.employee, ["bank_name", "bank_ac_no"], as_dict=1)
		if emp:
			self.bank_name = emp.bank_name
			self.bank_account_no = emp.bank_ac_no

	def process_salary_based_on_leave(self, lwp=0):
		self.get_leave_details(lwp=lwp)
		self.calculate_net_pay()

def unlink_ref_doc_from_salary_slip(ref_no):
	linked_ss = daffy.db.sql_list("""select name from `tabSalary Slip`
	where journal_entry=%s and docstatus < 2""", (ref_no))
	if linked_ss:
		for ss in linked_ss:
			ss_doc = daffy.get_doc("Salary Slip", ss)
			daffy.db.set_value("Salary Slip", ss_doc.name, "journal_entry", "")

def generate_password_for_pdf(policy_template, employee):
	employee = daffy.get_doc("Employee", employee)
	return policy_template.format(**employee.as_dict())
