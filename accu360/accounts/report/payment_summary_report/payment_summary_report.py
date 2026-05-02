# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import flt
from daffy import msgprint, _
from daffy.model.meta import get_field_precision

def execute(filters, additional_table_columns=None, additional_query_columns=None):
	payment_entry_list = get_payments(filters, additional_query_columns)
	columns, accounts = get_columns(payment_entry_list,additional_table_columns)

	if not payment_entry_list:
		msgprint(_("No record found"))
		return columns, payment_entry_list

	payment_entry_map = get_payment_entry_map(payment_entry_list)


	data = []
	for pe in payment_entry_list:
		row = {
			'name': pe.name,
			'party': pe.party,
			'party_name': pe.party_name,
			'payment_type': pe.payment_type,
			'paid_to': pe.paid_to,
			'reference_doctype': pe.reference_doctype if pe.reference_doctype else '',
			'reference_name': pe.reference_name if pe.reference_name else '',
			'total_amount': pe.total_amount if pe.total_amount else '',
			'allocated_amount': pe.allocated_amount if pe.allocated_amount else '',
			'paid_amount': pe.paid_amount,
			'unallocated_amount': pe.unallocated_amount,
			'total_allocated_amount': pe.total_allocated_amount
		}

		# map income values
		base_net_total = 0
		for acc in accounts:
			e_amount = flt(payment_entry_map.get(pe.name, {}).get(acc))
			base_net_total += e_amount
			row.update({
				daffy.scrub(acc): e_amount
			})


		data.append(row)

	return columns, data


def get_columns(payment_entry_list,additional_table_columns):
	"""return columns based on filters"""
	columns = [
		{
			'label': _("Payment Voucher"),
			'fieldname': 'name',
			'fieldtype': 'Link',
			'options': 'Payment Entry',
			'width': 120
		},
		{
			'label': _("Party"),
			'fieldname': 'party',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _("Party Name"),
			'fieldname': 'party_name',
			'fieldtype': 'Data',
			'width': 150
		},
	]

	if additional_table_columns:
		columns += additional_table_columns

	columns +=[
		{
			'label': _("Payment Type"),
			'fieldname': 'payment_type',
			'fieldtype': 'Data',
			'width': 100
		},
		{
			'label': _("Account Paid To"),
			'fieldname': 'paid_to',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _("Reference Type"),
			'fieldname': 'reference_doctype',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _("Reference Name"),
			'fieldname': 'reference_name',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _("Invoice Amt"),
			'fieldname': 'total_amount',
			'fieldtype': 'Currency',
			'width': 120
		},
		{
			'label': _("Allocated Amt"),
			'fieldname': 'allocated_amount',
			'fieldtype': 'Currency',
			'width': 120
		},
		{
			'label': _("Paid Amount"),
			'fieldname': 'paid_amount',
			'fieldtype': 'Currency',
			'width': 100
		},
		{
			'label': _("Unallocated Amt"),
			'fieldname': 'unallocated_amount',
			'fieldtype': 'Currency',
			'width': 120
		},
		{
			'label': _("Total Allocated Amt"),
			'fieldname': 'total_allocated_amount',
			'fieldtype': 'Currency',
			'width': 120
		}
	]

	accounts = []
	accounts_columns = []

	if payment_entry_list:
		accounts = daffy.db.sql_list("""select distinct account
			from `tabPayment Entry Deduction` where docstatus = 1 and parent in (%s)
			order by account""" %
			', '.join(['%s']*len(payment_entry_list)), tuple([pe.name for pe in payment_entry_list]))


	for account in accounts:
		accounts_columns.append({
			"label": account,
			"fieldname": daffy.scrub(account),
			"fieldtype": "Currency",
			"options": 'currency',
			"width": 120
		})


	columns = columns + accounts_columns

	return columns, accounts


def get_conditions(filters):
	conditions = ""

	if filters.get("payment_type"): conditions += " and payment_type = %(payment_type)s"
	if filters.get("party"): conditions += " and party = %(party)s"


	if filters.get("from_date"): conditions += " and posting_date >= %(from_date)s"
	if filters.get("to_date"): conditions += " and posting_date <= %(to_date)s"

	return conditions


def get_payments(filters, additional_query_columns):
	if additional_query_columns:
		additional_query_columns = ', ' + ', '.join(additional_query_columns)

	conditions = get_conditions(filters)
	return daffy.db.sql("""
		select a.name, a.party, a.party_name, a.payment_type, a.paid_to, 
		b.reference_doctype, b.reference_name, b.total_amount, b.allocated_amount,
		a.paid_amount, a.unallocated_amount,a.total_allocated_amount
		from `tabPayment Entry` a left join `tabPayment Entry Reference` b on a.name=b.parent
		where a.docstatus = 1 %s order by a.posting_date desc, a.name desc""".format(additional_query_columns or '') %
		conditions, filters, as_dict=1)



def get_payment_entry_map(payment_entry_list):
	e_details = daffy.db.sql("""select parent, account, amount
		from `tabPayment Entry Deduction` where parent in (%s) group by parent, account""" %
		', '.join(['%s']*len(payment_entry_list)), tuple([pe.name for pe in payment_entry_list]), as_dict=1)

	payment_entry_map = {}
	for d in e_details:
		payment_entry_map.setdefault(d.parent, daffy._dict()).setdefault(d.account, [])
		payment_entry_map[d.parent][d.account] = flt(d.amount)

	return payment_entry_map

