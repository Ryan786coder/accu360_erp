# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt
from __future__ import unicode_literals
import daffy
from daffy import _
from accu360.accu360_integrations.doctype.gocardless_settings.gocardless_settings import gocardless_initialization, get_gateway_controller

no_cache = 1

expected_keys = ('redirect_flow_id', 'reference_doctype', 'reference_docname')

def get_context(context):
	context.no_cache = 1

	# all these keys exist in form_dict
	if not (set(expected_keys) - set(daffy.form_dict.keys())):
		for key in expected_keys:
			context[key] = daffy.form_dict[key]

	else:
		daffy.redirect_to_message(_('Some information is missing'),
			_('Looks like someone sent you to an incomplete URL. Please ask them to look into it.'))
		daffy.local.flags.redirect_location = daffy.local.response.location
		raise daffy.Redirect

@daffy.whitelist(allow_guest=True)
def confirm_payment(redirect_flow_id, reference_doctype, reference_docname):

	client = gocardless_initialization(reference_docname)

	try:
		redirect_flow = client.redirect_flows.complete(
			redirect_flow_id,
			params={
				"session_token": daffy.session.user
		})

		confirmation_url = redirect_flow.confirmation_url
		gocardless_success_page = daffy.get_hooks('gocardless_success_page')
		if gocardless_success_page:
			confirmation_url = daffy.get_attr(gocardless_success_page[-1])(reference_doctype, reference_docname)

		data = {
			"mandate": redirect_flow.links.mandate,
			"customer": redirect_flow.links.customer,
			"redirect_to": confirmation_url,
			"redirect_message": "Mandate successfully created",
			"reference_doctype": reference_doctype,
			"reference_docname": reference_docname
		}

		try:
			create_mandate(data)
		except Exception as e:
			daffy.log_error(e, "GoCardless Mandate Registration Error")

		gateway_controller = get_gateway_controller(reference_docname)
		daffy.get_doc("GoCardless Settings", gateway_controller).create_payment_request(data)

		return {"redirect_to": confirmation_url}

	except Exception as e:
		daffy.log_error(e, "GoCardless Payment Error")
		return {"redirect_to": '/integrations/payment-failed'}


def create_mandate(data):
	data = daffy._dict(data)
	daffy.logger().debug(data)

	mandate = data.get('mandate')

	if daffy.db.exists("GoCardless Mandate", mandate):
		return

	else:
		reference_doc = daffy.db.get_value(data.get('reference_doctype'), data.get('reference_docname'), ["reference_doctype", "reference_name"], as_dict=1)
		accu360_customer = daffy.db.get_value(reference_doc.reference_doctype, reference_doc.reference_name, ["customer_name"], as_dict=1)

		try:
			daffy.get_doc({
			"doctype": "GoCardless Mandate",
			"mandate": mandate,
			"customer": accu360_customer.customer_name,
			"gocardless_customer": data.get('customer')
			}).insert(ignore_permissions=True)

		except Exception:
			daffy.log_error(daffy.get_traceback())