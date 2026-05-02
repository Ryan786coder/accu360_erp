from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('hr', 'doctype', 'salary_detail')
	daffy.reload_doc('hr', 'doctype', 'salary_component')

	daffy.db.sql("update `tabSalary Component` set is_tax_applicable=1 where type='Earning'")

	daffy.db.sql("""update `tabSalary Component` set variable_based_on_taxable_salary=1
	    where type='Deduction' and name in ('TDS', 'Tax Deducted at Source')""")

	daffy.db.sql("""update `tabSalary Detail` set is_tax_applicable=1
	    where parentfield='earnings' and statistical_component=0""")
	daffy.db.sql("""update `tabSalary Detail` set variable_based_on_taxable_salary=1
	    where parentfield='deductions' and salary_component in ('TDS', 'Tax Deducted at Source')""")