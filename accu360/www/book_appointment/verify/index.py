import daffy

from daffy.utils.verified_command import verify_request
@daffy.whitelist(allow_guest=True)
def get_context(context):
	if not verify_request():
		context.success = False
		return context

	email = daffy.form_dict['email']
	appointment_name = daffy.form_dict['appointment']

	if email and appointment_name:
		appointment = daffy.get_doc('Appointment',appointment_name)
		appointment.set_verified(email)
		context.success = True
		return context
	else:
		context.success = False
		return context