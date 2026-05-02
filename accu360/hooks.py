from __future__ import unicode_literals
from daffy import _

app_name = "accu360"
app_title = "Accu360"
app_publisher = "Nano Informatics Pvt. Ltd."
app_description = """ERP made simple"""
app_icon = "fa fa-th"
app_color = "#e74c3c"
app_email = "info@nanoinformatics.in"
app_license = "GNU General Public License (v3)"
source_link = "https://github.com/daffy/accu360"
app_logo_url = '/assets/accu360/images/accu360 _logo_80x32_white.png'
app_logo_url_dark = '/assets/accu360/images/accu360_logo_80x32_Black.png'
fixtures = ["Custom Script", "Gate Pass Category"]



develop_version = '2.1.0'
#develop_version = '12.x.x-develop'
#Git Comment

app_include_js = [
		"assets/js/accu360.min.js",
		"/assets/daffy/node_modules/vuesax/dist/vuesax.umd.min.js",
		"/assets/js/crm-workspace.min.js",
		"/assets/accu360/js/firebase-app-compat.js",
		"/assets/accu360/js/firebase-messaging-compat.js",
		"/assets/accu360/js/messaging_receive_message.js"
]
app_include_css = "assets/css/accu360.css"
web_include_js = "assets/js/accu360-web.min.js"
web_include_css = "assets/css/accu360-web.css"

doctype_js = {
	"Communication": "public/js/communication.js",
	"Event": "public/js/event.js",
	"Website Theme": "public/js/website_theme.js",
	"Newsletter": "public/js/newsletter.js"

}

page_js = {
	"fcm-test" : "/assets/accu360/js/firebase-app.js"
}

welcome_email = "accu360.setup.utils.welcome_email"

# setup wizard
setup_wizard_requires = "assets/accu360/js/setup_wizard.js"
setup_wizard_stages = "accu360.setup.setup_wizard.setup_wizard.get_setup_stages"
setup_wizard_test = "accu360.setup.setup_wizard.test_setup_wizard.run_setup_wizard_test"

before_install = "accu360.setup.install.check_setup_wizard_not_completed"
after_install = "accu360.setup.install.after_install"

boot_session = "accu360.startup.boot.boot_session"
notification_config = "accu360.startup.notifications.get_notification_config"
get_help_messages = "accu360.utilities.activation.get_help_messages"
get_user_progress_slides = "accu360.utilities.user_progress.get_user_progress_slides"
update_and_get_user_progress = "accu360.utilities.user_progress_utils.update_default_domain_actions_and_get_state"
leaderboards = "accu360.startup.leaderboard.get_leaderboards"


on_session_creation = [
	"accu360.portal.utils.create_customer_or_supplier",
	"accu360.shopping_cart.utils.set_cart_count"
]
on_logout = "accu360.shopping_cart.utils.clear_cart_count"

treeviews = ['Account', 'Cost Center', 'Warehouse', 'Item Group', 'Customer Group', 'Sales Person', 'Territory', 'Assessment Group', 'Department']

# website
update_website_context = ["accu360.shopping_cart.utils.update_website_context", "accu360.education.doctype.education_settings.education_settings.update_website_context"]
my_account_context = "accu360.shopping_cart.utils.update_my_account_context"

email_append_to = ["Job Applicant", "Lead", "Opportunity", "Issue"]

calendars = ["Task", "Work Order", "Leave Application", "Sales Order", "Holiday List", "Course Schedule"]



domains = {
	'Agriculture': 'accu360.domains.agriculture',
	'Distribution': 'accu360.domains.distribution',
	'Education': 'accu360.domains.education',
	'Healthcare': 'accu360.domains.healthcare',
	'Hospitality': 'accu360.domains.hospitality',
	'Manufacturing': 'accu360.domains.manufacturing',
	'Non Profit': 'accu360.domains.non_profit',
	'Retail': 'accu360.domains.retail',
	'Services': 'accu360.domains.services',
}

website_generators = ["Item Group", "Item", "BOM", "Sales Partner",
	"Job Opening", "Student Admission"]

website_context = {
	"favicon": 	"/assets/accu360/images/accu360_icon64x64.png",
	"splash_image": "/assets/accu360/images/accu360_logo_blck_1000x392.png"
}

website_route_rules = [
	{"from_route": "/orders", "to_route": "Sales Order"},
	{"from_route": "/orders/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Sales Order",
			"parents": [{"label": _("Orders"), "route": "orders"}]
		}
	},
	{"from_route": "/invoices", "to_route": "Sales Invoice"},
	{"from_route": "/invoices/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Sales Invoice",
			"parents": [{"label": _("Invoices"), "route": "invoices"}]
		}
	},
	{"from_route": "/supplier-quotations", "to_route": "Supplier Quotation"},
	{"from_route": "/supplier-quotations/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Supplier Quotation",
			"parents": [{"label": _("Supplier Quotation"), "route": "supplier-quotations"}]
		}
	},
	{"from_route": "/purchase-orders", "to_route": "Purchase Order"},
	{"from_route": "/purchase-orders/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Purchase Order",
			"parents": [{"label": _("Purchase Order"), "route": "purchase-orders"}]
		}
	},
	{"from_route": "/purchase-invoices", "to_route": "Purchase Invoice"},
	{"from_route": "/purchase-invoices/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Purchase Invoice",
			"parents": [{"label": _("Purchase Invoice"), "route": "purchase-invoices"}]
		}
	},
	{"from_route": "/quotations", "to_route": "Quotation"},
	{"from_route": "/quotations/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Quotation",
			"parents": [{"label": _("Quotations"), "route": "quotations"}]
		}
	},
	{"from_route": "/shipments", "to_route": "Delivery Note"},
	{"from_route": "/shipments/<path:name>", "to_route": "order",
		"defaults": {
			"doctype": "Delivery Note",
			"parents": [{"label": _("Shipments"), "route": "shipments"}]
		}
	},
	{"from_route": "/rfq", "to_route": "Request for Quotation"},
	{"from_route": "/rfq/<path:name>", "to_route": "rfq",
		"defaults": {
			"doctype": "Request for Quotation",
			"parents": [{"label": _("Request for Quotation"), "route": "rfq"}]
		}
	},
	{"from_route": "/addresses", "to_route": "Address"},
	{"from_route": "/addresses/<path:name>", "to_route": "addresses",
		"defaults": {
			"doctype": "Address",
			"parents": [{"label": _("Addresses"), "route": "addresses"}]
		}
	},
	{"from_route": "/jobs", "to_route": "Job Opening"},
	{"from_route": "/admissions", "to_route": "Student Admission"},
	{"from_route": "/boms", "to_route": "BOM"},
	{"from_route": "/timesheets", "to_route": "Timesheet"},
	{"from_route": "/material-requests", "to_route": "Material Request"},
	{"from_route": "/material-requests/<path:name>", "to_route": "material_request_info",
		"defaults": {
			"doctype": "Material Request",
			"parents": [{"label": _("Material Request"), "route": "material-requests"}]
		}
	},
]

standard_portal_menu_items = [
	{"title": _("Personal Details"), "route": "/personal-details", "reference_doctype": "Patient", "role": "Patient"},
	{"title": _("Projects"), "route": "/project", "reference_doctype": "Project"},
	{"title": _("Request for Quotations"), "route": "/rfq", "reference_doctype": "Request for Quotation", "role": "Supplier"},
	{"title": _("Supplier Quotation"), "route": "/supplier-quotations", "reference_doctype": "Supplier Quotation", "role": "Supplier"},
	{"title": _("Purchase Orders"), "route": "/purchase-orders", "reference_doctype": "Purchase Order", "role": "Supplier"},
	{"title": _("Purchase Invoices"), "route": "/purchase-invoices", "reference_doctype": "Purchase Invoice", "role": "Supplier"},
	{"title": _("Quotations"), "route": "/quotations", "reference_doctype": "Quotation", "role":"Customer"},
	{"title": _("Orders"), "route": "/orders", "reference_doctype": "Sales Order", "role":"Customer"},
	{"title": _("Invoices"), "route": "/invoices", "reference_doctype": "Sales Invoice", "role":"Customer"},
	{"title": _("Shipments"), "route": "/shipments", "reference_doctype": "Delivery Note", "role":"Customer"},
	{"title": _("Issues"), "route": "/issues", "reference_doctype": "Issue", "role":"Customer"},
	{"title": _("Addresses"), "route": "/addresses", "reference_doctype": "Address"},
	{"title": _("Timesheets"), "route": "/timesheets", "reference_doctype": "Timesheet", "role":"Customer"},
	{"title": _("Lab Test"), "route": "/lab-test", "reference_doctype": "Lab Test", "role":"Patient"},
	{"title": _("Prescription"), "route": "/prescription", "reference_doctype": "Patient Encounter", "role":"Patient"},
	{"title": _("Patient Appointment"), "route": "/patient-appointments", "reference_doctype": "Patient Appointment", "role":"Patient"},
	{"title": _("Fees"), "route": "/fees", "reference_doctype": "Fees", "role":"Student"},
	{"title": _("Newsletter"), "route": "/newsletters", "reference_doctype": "Newsletter"},
	{"title": _("Admission"), "route": "/admissions", "reference_doctype": "Student Admission", "role": "Student"},
	{"title": _("Certification"), "route": "/certification", "reference_doctype": "Certification Application", "role": "Non Profit Portal User"},
	{"title": _("Material Request"), "route": "/material-requests", "reference_doctype": "Material Request", "role": "Customer"},
	{"title": _("Appointment Booking"), "route": "/book_appointment"},
]

default_roles = [
	{'role': 'Customer', 'doctype':'Contact', 'email_field': 'email_id'},
	{'role': 'Supplier', 'doctype':'Contact', 'email_field': 'email_id'},
	{'role': 'Student', 'doctype':'Student', 'email_field': 'student_email_id'},
]

sounds = [
	{"name": "incoming-call", "src": "/assets/accu360/sounds/incoming-call.mp3", "volume": 0.2},
	{"name": "call-disconnect", "src": "/assets/accu360/sounds/call-disconnect.mp3", "volume": 0.2},
]

has_website_permission = {
	"Sales Order": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Quotation": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Sales Invoice": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Supplier Quotation": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Purchase Order": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Purchase Invoice": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Material Request": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Delivery Note": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Issue": "accu360.support.doctype.issue.issue.has_website_permission",
	"Timesheet": "accu360.controllers.website_list_for_contact.has_website_permission",
	"Lab Test": "accu360.healthcare.web_form.lab_test.lab_test.has_website_permission",
	"Patient Encounter": "accu360.healthcare.web_form.prescription.prescription.has_website_permission",
	"Patient Appointment": "accu360.healthcare.web_form.patient_appointments.patient_appointments.has_website_permission",
	"Patient": "accu360.healthcare.web_form.personal_details.personal_details.has_website_permission"
}

dump_report_map = "accu360.startup.report_data_map.data_map"

before_tests = "accu360.setup.utils.before_tests"

standard_queries = {
	"Customer": "accu360.selling.doctype.customer.customer.get_customer_list",
	"Healthcare Practitioner": "accu360.healthcare.doctype.healthcare_practitioner.healthcare_practitioner.get_practitioner_list"
}

doc_events = {
	"Stock Entry": {
		"on_submit": "accu360.stock.doctype.material_request.material_request.update_completed_and_requested_qty",
		"on_cancel": "accu360.stock.doctype.material_request.material_request.update_completed_and_requested_qty"
	},
	"User": {
		"after_insert": "daffy.contacts.doctype.contact.contact.update_contact",
		"validate": "accu360.hr.doctype.employee.employee.validate_employee_role",
		"on_update": ["accu360.hr.doctype.employee.employee.update_user_permissions",
			"accu360.portal.utils.set_default_role"]
	},
	("Sales Taxes and Charges Template", 'Price List'): {
		"on_update": "accu360.shopping_cart.doctype.shopping_cart_settings.shopping_cart_settings.validate_cart_settings"
	},
	"Website Settings": {
		"validate": "accu360.portal.doctype.products_settings.products_settings.home_page_is_products"
	},
	"Tax Category": {
		"validate": "accu360.regional.india.utils.validate_tax_category"
	},
	"Sales Invoice": {
		"on_submit": ["accu360.regional.create_transaction_log", "accu360.regional.italy.utils.sales_invoice_on_submit"],
		"on_cancel": "accu360.regional.italy.utils.sales_invoice_on_cancel",
		"on_trash": "accu360.regional.check_deletion_permission",
		"validate": ["accu360.regional.india.utils.set_transporter_address", "accu360.regional.india.utils.update_taxable_values", "accu360.regional.india.utils.validate_document_name"]
	},
	"Purchase Invoice": {
		"validate": "accu360.regional.india.utils.update_grand_total_for_rcm"
	},
	"Payment Entry": {
		"on_submit": ["accu360.regional.create_transaction_log", "accu360.accounts.doctype.payment_request.payment_request.update_payment_req_status"],
		"on_trash": "accu360.regional.check_deletion_permission"
	},
	'Address': {
		'validate': ['accu360.regional.india.utils.validate_gstin_for_india', 'accu360.regional.italy.utils.set_state_code', 'accu360.regional.india.utils.update_gst_category']
	},
	('Sales Invoice', 'Sales Order', 'Delivery Note', 'Purchase Invoice', 'Purchase Order', 'Purchase Receipt'): {
		'validate': ['accu360.regional.india.utils.set_place_of_supply']
	},
	"Contact": {
		"on_trash": "accu360.support.doctype.issue.issue.update_issue",
		"after_insert": "accu360.communication.doctype.call_log.call_log.set_caller_information",
		"validate": "accu360.crm.utils.update_lead_phone_numbers"
	},
	"Lead": {
		"after_insert": "accu360.communication.doctype.call_log.call_log.set_caller_information"
	},
	"Email Unsubscribe": {
		"after_insert": "accu360.crm.doctype.email_campaign.email_campaign.unsubscribe_recipient"
	}
}

scheduler_events = {
	"all": [
		"accu360.projects.doctype.project.project.project_status_update_reminder",
		"accu360.healthcare.doctype.patient_appointment.patient_appointment.set_appointment_reminder",
		"accu360.hr.doctype.employee_checkin.employee_checkin.check_checkin_no_in",
		"accu360.hr.doctype.employee_checkin.employee_checkin.check_checkin_no_out",
	],
	"hourly": [
		'accu360.hr.doctype.daily_work_summary_group.daily_work_summary_group.trigger_emails',
		"accu360.accounts.doctype.subscription.subscription.process_all",
		"accu360.accu360_integrations.doctype.amazon_mws_settings.amazon_mws_settings.schedule_get_order_details",
		"accu360.accounts.doctype.gl_entry.gl_entry.rename_gle_sle_docs",
		"accu360.accu360_integrations.doctype.plaid_settings.plaid_settings.automatic_synchronization",
		"accu360.projects.doctype.project.project.hourly_reminder",
		"accu360.projects.doctype.project.project.collect_project_status",
		"accu360.hr.doctype.shift_type.shift_type.process_auto_attendance_for_all_shifts",
		"accu360.support.doctype.issue.issue.set_service_level_agreement_variance",
	],
	"daily": [
		"accu360.stock.reorder_item.reorder_item",
		"accu360.support.doctype.issue.issue.auto_close_tickets",
		"accu360.crm.doctype.opportunity.opportunity.auto_close_opportunity",
		"accu360.controllers.accounts_controller.update_invoice_status",
		"accu360.accounts.doctype.fiscal_year.fiscal_year.auto_create_fiscal_year",
		"accu360.hr.doctype.employee.employee.send_birthday_reminders",
		"accu360.projects.doctype.task.task.set_tasks_as_overdue",
		"accu360.assets.doctype.asset.depreciation.post_depreciation_entries",
		"accu360.hr.doctype.daily_work_summary_group.daily_work_summary_group.send_summary",
		"accu360.stock.doctype.serial_no.serial_no.update_maintenance_status",
		"accu360.buying.doctype.supplier_scorecard.supplier_scorecard.refresh_scorecards",
		"accu360.setup.doctype.company.company.cache_companies_monthly_sales_history",
		"accu360.assets.doctype.asset.asset.update_maintenance_status",
		"accu360.assets.doctype.asset.asset.make_post_gl_entry",
		"accu360.crm.doctype.contract.contract.update_status_for_contracts",
		"accu360.projects.doctype.project.project.update_project_sales_billing",
		"accu360.projects.doctype.project.project.send_project_status_email_to_users",
		"accu360.quality_management.doctype.quality_review.quality_review.review",
		"accu360.support.doctype.service_level_agreement.service_level_agreement.check_agreement_status",
		"accu360.crm.doctype.email_campaign.email_campaign.send_email_to_leads_or_contacts",
		"accu360.crm.doctype.email_campaign.email_campaign.set_email_campaign_status",
		"accu360.selling.doctype.quotation.quotation.set_expired_status",
		"accu360.assets.doctype.asset_maintenance_log.asset_maintenance_log.update_maintenance_log_status"
	],
	"daily_long": [
		"accu360.setup.doctype.email_digest.email_digest.send",
		"accu360.manufacturing.doctype.bom_update_tool.bom_update_tool.update_latest_price_in_all_boms",
		"accu360.hr.doctype.leave_ledger_entry.leave_ledger_entry.process_expired_allocation",
		"accu360.hr.utils.generate_leave_encashment"
	],
	"monthly_long": [
		"accu360.accounts.deferred_revenue.convert_deferred_revenue_to_income",
		"accu360.accounts.deferred_revenue.convert_deferred_expense_to_expense",
		"accu360.hr.utils.allocate_earned_leaves"
	]
}

email_brand_image = "assets/accu360/images/accu360-logo.jpg"

default_mail_footer = """
	<span>
		Sent via
		<a class="text-muted" href="https://accu360.in?source=via_email_footer" target="_blank">
			ACCU360 ERP
		</a>
	</span>
"""

get_translated_dict = {
	("doctype", "Global Defaults"): "daffy.geo.country_info.get_translated_dict"
}

bot_parsers = [
	'accu360.utilities.bot.FindItemBot',
]

get_site_info = 'accu360.utilities.get_site_info'

payment_gateway_enabled = "accu360.accounts.utils.create_payment_gateway_account"

regional_overrides = {
	'France': {
		'accu360.tests.test_regional.test_method': 'accu360.regional.france.utils.test_method'
	},
	'India': {
		'accu360.tests.test_regional.test_method': 'accu360.regional.india.utils.test_method',
		'accu360.controllers.taxes_and_totals.get_itemised_tax_breakup_header': 'accu360.regional.india.utils.get_itemised_tax_breakup_header',
		'accu360.controllers.taxes_and_totals.get_itemised_tax_breakup_data': 'accu360.regional.india.utils.get_itemised_tax_breakup_data',
		'accu360.accounts.party.get_regional_address_details': 'accu360.regional.india.utils.get_regional_address_details',
		'accu360.hr.utils.calculate_annual_eligible_hra_exemption': 'accu360.regional.india.utils.calculate_annual_eligible_hra_exemption',
		'accu360.hr.utils.calculate_hra_exemption_for_period': 'accu360.regional.india.utils.calculate_hra_exemption_for_period',
		'accu360.accounts.doctype.purchase_invoice.purchase_invoice.make_regional_gl_entries': 'accu360.regional.india.utils.make_regional_gl_entries',
		'accu360.controllers.accounts_controller.validate_einvoice_fields': 'accu360.regional.india.e_invoice.utils.validate_einvoice_fields'
	},
	'United Arab Emirates': {
		'accu360.controllers.taxes_and_totals.update_itemised_tax_data': 'accu360.regional.united_arab_emirates.utils.update_itemised_tax_data'
	},
	'Saudi Arabia': {
		'accu360.controllers.taxes_and_totals.update_itemised_tax_data': 'accu360.regional.united_arab_emirates.utils.update_itemised_tax_data'
	},
	'Italy': {
		'accu360.controllers.taxes_and_totals.update_itemised_tax_data': 'accu360.regional.italy.utils.update_itemised_tax_data',
		'accu360.controllers.accounts_controller.validate_regional': 'accu360.regional.italy.utils.sales_invoice_validate',
	}
}
user_privacy_documents = [
	{
		'doctype': 'Lead',
		'match_field': 'email_id',
		'personal_fields': ['phone', 'mobile_no', 'fax', 'website', 'lead_name'],
	},
	{
		'doctype': 'Opportunity',
		'match_field': 'contact_email',
		'personal_fields': ['contact_mobile', 'contact_display', 'customer_name'],
	}
]

# ERPNext doctypes for Global Search
global_search_doctypes = {
	"Default": [
		{"doctype": "Customer", "index": 0},
		{"doctype": "Supplier", "index": 1},
		{"doctype": "Item", "index": 2},
		{"doctype": "Warehouse", "index": 3},
		{"doctype": "Account", "index": 4},
		{"doctype": "Employee", "index": 5},
		{"doctype": "BOM", "index": 6},
		{"doctype": "Sales Invoice", "index": 7},
		{"doctype": "Sales Order", "index": 8},
		{"doctype": "Quotation", "index": 9},
		{"doctype": "Work Order", "index": 10},
		{"doctype": "Purchase Receipt", "index": 11},
		{"doctype": "Purchase Invoice", "index": 12},
		{"doctype": "Delivery Note", "index": 13},
		{"doctype": "Stock Entry", "index": 14},
		{"doctype": "Material Request", "index": 15},
		{"doctype": "Delivery Trip", "index": 16},
		{"doctype": "Pick List", "index": 17},
		{"doctype": "Salary Slip", "index": 18},
		{"doctype": "Leave Application", "index": 19},
		{"doctype": "Expense Claim", "index": 20},
		{"doctype": "Payment Entry", "index": 21},
		{"doctype": "Lead", "index": 22},
		{"doctype": "Opportunity", "index": 23},
		{"doctype": "Item Price", "index": 24},
		{"doctype": "Purchase Taxes and Charges Template", "index": 25},
		{"doctype": "Sales Taxes and Charges", "index": 26},
		{"doctype": "Asset", "index": 27},
		{"doctype": "Project", "index": 28},
		{"doctype": "Task", "index": 29},
		{"doctype": "Timesheet", "index": 30},
		{"doctype": "Issue", "index": 31},
		{"doctype": "Serial No", "index": 32},
		{"doctype": "Batch", "index": 33},
		{"doctype": "Branch", "index": 34},
		{"doctype": "Department", "index": 35},
		{"doctype": "Employee Grade", "index": 36},
		{"doctype": "Designation", "index": 37},
		{"doctype": "Job Opening", "index": 38},
		{"doctype": "Job Applicant", "index": 39},
		{"doctype": "Job Offer", "index": 40},
		{"doctype": "Salary Structure Assignment", "index": 41},
		{"doctype": "Appraisal", "index": 42},
		{"doctype": "Loan", "index": 43},
		{"doctype": "Maintenance Schedule", "index": 44},
		{"doctype": "Maintenance Visit", "index": 45},
		{"doctype": "Warranty Claim", "index": 46},
	],
	"Healthcare": [
		{'doctype': 'Patient', 'index': 1},
		{'doctype': 'Medical Department', 'index': 2},
		{'doctype': 'Vital Signs', 'index': 3},
		{'doctype': 'Healthcare Practitioner', 'index': 4},
		{'doctype': 'Patient Appointment', 'index': 5},
		{'doctype': 'Healthcare Service Unit', 'index': 6},
		{'doctype': 'Patient Encounter', 'index': 7},
		{'doctype': 'Antibiotic', 'index': 8},
		{'doctype': 'Diagnosis', 'index': 9},
		{'doctype': 'Lab Test', 'index': 10},
		{'doctype': 'Clinical Procedure', 'index': 11},
		{'doctype': 'Inpatient Record', 'index': 12},
		{'doctype': 'Sample Collection', 'index': 13},
		{'doctype': 'Patient Medical Record', 'index': 14},
		{'doctype': 'Appointment Type', 'index': 15},
		{'doctype': 'Fee Validity', 'index': 16},
		{'doctype': 'Practitioner Schedule', 'index': 17},
		{'doctype': 'Dosage Form', 'index': 18},
		{'doctype': 'Lab Test Sample', 'index': 19},
		{'doctype': 'Prescription Duration', 'index': 20},
		{'doctype': 'Prescription Dosage', 'index': 21},
		{'doctype': 'Sensitivity', 'index': 22},
		{'doctype': 'Complaint', 'index': 23},
		{'doctype': 'Medical Code', 'index': 24},
	],
	"Education": [
		{'doctype': 'Article', 'index': 1},
		{'doctype': 'Video', 'index': 2},
		{'doctype': 'Topic', 'index': 3},
		{'doctype': 'Course', 'index': 4},
		{'doctype': 'Program', 'index': 5},
		{'doctype': 'Quiz', 'index': 6},
		{'doctype': 'Question', 'index': 7},
		{'doctype': 'Fee Schedule', 'index': 8},
		{'doctype': 'Fee Structure', 'index': 9},
		{'doctype': 'Fees', 'index': 10},
		{'doctype': 'Student Group', 'index': 11},
		{'doctype': 'Student', 'index': 12},
		{'doctype': 'Instructor', 'index': 13},
		{'doctype': 'Course Activity', 'index': 14},
		{'doctype': 'Quiz Activity', 'index': 15},
		{'doctype': 'Course Enrollment', 'index': 16},
		{'doctype': 'Program Enrollment', 'index': 17},
		{'doctype': 'Student Language', 'index': 18},
		{'doctype': 'Student Applicant', 'index': 19},
		{'doctype': 'Assessment Result', 'index': 20},
		{'doctype': 'Assessment Plan', 'index': 21},
		{'doctype': 'Grading Scale', 'index': 22},
		{'doctype': 'Guardian', 'index': 23},
		{'doctype': 'Student Leave Application', 'index': 24},
		{'doctype': 'Student Log', 'index': 25},
		{'doctype': 'Room', 'index': 26},
		{'doctype': 'Course Schedule', 'index': 27},
		{'doctype': 'Student Attendance', 'index': 28},
		{'doctype': 'Announcement', 'index': 29},
		{'doctype': 'Student Category', 'index': 30},
		{'doctype': 'Assessment Group', 'index': 31},
		{'doctype': 'Student Batch Name', 'index': 32},
		{'doctype': 'Assessment Criteria', 'index': 33},
		{'doctype': 'Academic Year', 'index': 34},
		{'doctype': 'Academic Term', 'index': 35},
		{'doctype': 'School House', 'index': 36},
		{'doctype': 'Student Admission', 'index': 37},
		{'doctype': 'Fee Category', 'index': 38},
		{'doctype': 'Assessment Code', 'index': 39},
		{'doctype': 'Discussion', 'index': 40},
	],
	"Agriculture": [
		{'doctype': 'Weather', 'index': 1},
		{'doctype': 'Soil Texture', 'index': 2},
		{'doctype': 'Water Analysis', 'index': 3},
		{'doctype': 'Soil Analysis', 'index': 4},
		{'doctype': 'Plant Analysis', 'index': 5},
		{'doctype': 'Agriculture Analysis Criteria', 'index': 6},
		{'doctype': 'Disease', 'index': 7},
		{'doctype': 'Crop', 'index': 8},
		{'doctype': 'Fertilizer', 'index': 9},
		{'doctype': 'Crop Cycle', 'index': 10}
	],
	"Non Profit": [
		{'doctype': 'Certified Consultant', 'index': 1},
		{'doctype': 'Certification Application', 'index': 2},
		{'doctype': 'Volunteer', 'index': 3},
		{'doctype': 'Membership', 'index': 4},
		{'doctype': 'Member', 'index': 5},
		{'doctype': 'Donor', 'index': 6},
		{'doctype': 'Chapter', 'index': 7},
		{'doctype': 'Grant Application', 'index': 8},
		{'doctype': 'Volunteer Type', 'index': 9},
		{'doctype': 'Donor Type', 'index': 10},
		{'doctype': 'Membership Type', 'index': 11}
	],
	"Hospitality": [
		{'doctype': 'Hotel Room', 'index': 0},
		{'doctype': 'Hotel Room Reservation', 'index': 1},
		{'doctype': 'Hotel Room Pricing', 'index': 2},
		{'doctype': 'Hotel Room Package', 'index': 3},
		{'doctype': 'Hotel Room Type', 'index': 4}
	]
}

