# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from operator import itemgetter



def execute(filters=None):
	if not filters: filters = {}

	columns = get_columns()
	data = get_repair_and_maintenance(filters)
	return columns, data

def get_columns():
	columns = [{
		'label': ('Asset'),
		'fieldtype': 'Link',
		'fieldname': 'asset',
		'width': 170,
		'options': 'Asset'
	},{
		'label': ('Asset Name'),
		'fieldtype': 'Data',
		'fieldname': 'asset_name',
		'width': 170
	}, {
		'label': ('Source Document'),
		'fieldtype': 'Data',
		'fieldname': 'source_doc',
		'width': 150
	},{
		'label': ('Type'),
		'fieldtype': 'Data',
		'fieldname': 'type',
		'width': 80
	}, {
		'label': ('Asset Repair'),
		'fieldtype': 'Link',
		'fieldname': 'asset_repair',
		'width': 150,
		'options': 'Asset Repair'
	},{
		'label': ('Asset Maintenance Log'),
		'fieldtype': 'Link',
		'fieldname': 'maintenance_log',
		'width': 150,
		'options': 'Asset Maintenance Log'
	},{
		'label': ('Completion Date'),
		'fieldtype': 'Date',
		'fieldname': 'completion_date',
		'width': 100
	},{
		'label': ('Item Code'),
		'fieldtype': 'Link',
		'fieldname': 'item_code',
		'width': 140,
		'options': 'Item'
	},{
		'label': ('Item Name'),
		'fieldtype': 'Data',
		'fieldname': 'item_Name',
		'width': 140
	},{
		'label': ('Qty'),
		'fieldtype': 'Float',
		'fieldname': 'qty',
		'width': 80
	},{
		'label': ('Total Cost'),
		'fieldtype': 'Currency',
		'fieldname': 'total_cost',
		'width': 120
	},]
	return columns

def build_condition(filters):
	cond_ml = ""
	cond_rl = ""

	if filters.get('asset'):
		cond_ml += "and ml.asset_name = '{0}'".format(filters.get('asset'))
		cond_rl += "and rl.asset_name = '{0}'".format(filters.get('asset'))

	if filters.get('from_date') and filters.get('to_date'):
		cond_ml += " and date(ml.creation) between '{0}' and '{1}'".format(filters.get('from_date'), filters.get('to_date'))
		cond_rl += " and date(rl.creation) between '{0}' and '{1}'".format(filters.get('from_date'), filters.get('to_date'))

	return cond_ml, cond_rl


def get_items(se_name):
	return daffy.db.sql("""select item_code, item_name, qty, amount
		from `tabStock Entry Detail` where parent=%s and docstatus=1""",(se_name), as_dict=1)

def get_items_pi(po_name):
	return daffy.db.sql("""select item_code, item_name, qty, amount
		from `tabPurchase Invoice Item` where purchase_order=%s and docstatus=1""",(po_name), as_dict=1)

def get_items_pr(po_name):
	return daffy.db.sql("""select item_code, item_name, qty, amount
		from `tabPurchase Receipt Item` where purchase_order=%s and docstatus=1""",(po_name), as_dict=1)

def get_internal_logs(cond_ml, cond_rl):
	# _____________________ Asset Repair & Maintenance - Internal _____________________
	ml_se = daffy.db.sql('''
			select ml.creation, ml.name as maintenance, ml.completion_date, ml.asset_name, ml.item_name, 
			ml.source, se.total_amount,
			se.name as se_name from `tabAsset Maintenance Log` ml join `tabStock Entry`
			se on se.asset_maintenance_log_ref=ml.name where se.docstatus=1 {0}
		'''.format(cond_ml), as_dict=1)

	ar_se = daffy.db.sql('''
			select rl.creation, rl.name as repair, rl.asset_name, date(rl.completion_date) as completion_date, 
			rl.source, rl.item_name, se.total_amount,
			se.name as se_name from `tabAsset Repair` rl join `tabStock Entry`
			se on se.asset_repair_ref=rl.name where se.docstatus=1 {0}
		'''.format(cond_rl), as_dict=1)

	return ml_se, ar_se


def get_external_repair_logs(cond_ml, cond_rl):
	# _____________________ Asset Repair - External _____________________
	ar_pi = daffy.db.sql('''select
			rl.creation, rl.name as repair, rl.completion_date, rl.asset_name,
			rl.item_name, rl.source, sum(pii.amount) as total_amount, po.name as po_name, pii.amount as pi_amount
			from `tabAsset Repair` rl join `tabPurchase Order` po on po.asset_repair_ref=rl.name
			join `tabPurchase Invoice Item` pii on pii.purchase_order = po.name
			where pii.docstatus=1 {0} group by po.name
		'''.format(cond_rl), as_dict=1)

	ar_pr = daffy.db.sql('''select
			rl.creation, rl.name as repair, rl.completion_date, rl.asset_name,
			rl.item_name, rl.source, sum(pri.amount) as total_amount, po.name as po_name, pri.amount as pr_amount
			from `tabAsset Repair` rl join `tabPurchase Order` po on po.asset_repair_ref=rl.name
			join `tabPurchase Receipt Item` pri on pri.purchase_order = po.name
			where pri.docstatus=1 {0} group by po.name
		'''.format(cond_rl), as_dict=1)

	# Hack for none Values
	if len(ar_pi) == 1 and ar_pi[0].get('creation') == None:
		ar_pi = []
	if len(ar_pr) == 1 and ar_pr[0].get('creation') == None:
		ar_pr = []

	# Remove Purchase receipt items if Invoice exists
	ar_pi_name = [name.repair for name in ar_pi]
	for idx, val in enumerate(ar_pr):
		if val.repair in ar_pi_name:
			ar_pr.remove(val)

	return  ar_pi, ar_pr


def get_external_maintenance_logs(cond_ml, cond_rl):
	# _____________________ Asset Maintenance - External _____________________
	ml_pi = daffy.db.sql('''select
			ml.creation, ml.name as maintenance, ml.completion_date, ml.asset_name,
			ml.item_name, ml.source, sum(pii.amount) as total_amount, po.name as po_name, pii.amount as pi_amount
			from `tabAsset Maintenance Log` ml join `tabPurchase Order` po on po.asset_maintenance_log_ref=ml.name
			join `tabPurchase Invoice Item` pii on pii.purchase_order = po.name
			where pii.docstatus=1 {0} group by po.name
		'''.format(cond_ml), as_dict=1)

	ml_pr = daffy.db.sql('''select
			ml.creation, ml.name as maintenance, ml.completion_date, ml.asset_name,
			ml.item_name, ml.source, sum(pri.amount) as total_amount, po.name as po_name, pri.amount as pr_amount
			from `tabAsset Maintenance Log` ml join `tabPurchase Order` po on po.asset_maintenance_log_ref=ml.name
			join `tabPurchase Receipt Item` pri on pri.purchase_order = po.name
			where pri.docstatus=1 {0} group by po.name
		'''.format(cond_ml), as_dict=1)

	# Hack for none Values
	if len(ml_pi) == 1 and ml_pi[0].get('creation') == None:
		ml_pi = []
	if len(ml_pr) == 1 and ml_pr[0].get('creation') == None:
		ml_pr = []

	# Remove Purchase receipt items if Invoice exists
	ml_pi_name = [name.maintenance for name in ml_pi]
	for idx, val in enumerate(ml_pr):
		if val.maintenance in ml_pi_name:
			ml_pr.remove(val)

	return  ml_pi, ml_pr



def get_repair_and_maintenance(filters):
	data = []
	cond_ml, cond_rl = build_condition(filters)
	
	# Get Logs
	ml_se, ar_se = get_internal_logs(cond_ml, cond_rl)
	ar_pi, ar_pr = get_external_repair_logs(cond_ml, cond_rl)
	ml_pi, ml_pr = get_external_maintenance_logs(cond_ml, cond_rl)
	
	# ------------ Merging All Logs ----------------
	logs = ar_pi + ar_pr + ml_pi + ml_pr + ml_se + ar_se
	logs = sorted(logs, key=itemgetter('creation'), reverse=True)  


	for log in logs:
		data.append({
			"asset": log.asset_name,
			"asset_name": log.item_name,
			"source_doc": "Asset Repair" if log.repair else "Asset Maintenance Log",
			"type": log.source,
			"asset_repair": log.repair,
			"maintenance_log": log.maintenance,
			"completion_date": log.completion_date,
			"total_cost": log.total_amount,
			'indent': 0,
			'has_value': True
		})

		if log.pi_amount:
			for log in get_items_pi(log.po_name):
				data.append({
					"item_code": log.item_code,
					"item_Name": log.item_name,
					"qty": log.qty,
					"total_cost": log.amount,
					'indent': 1,
					'has_value': True
				})

		elif log.pr_amount:
			for log in get_items_pr(log.po_name):
				data.append({
					"item_code": log.item_code,
					"item_Name": log.item_name,
					"qty": log.qty,
					"total_cost": log.amount,
					'indent': 1,
					'has_value': True
				})

		elif log.se_name:
			for log in get_items(log.se_name):
				data.append({
					"item_code": log.item_code,
					"item_Name": log.item_name,
					"qty": log.qty,
					"total_cost": log.amount,
					'indent': 1,
					'has_value': True
				})

	return data
