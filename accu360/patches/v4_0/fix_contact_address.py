from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("website", "doctype", "contact_us_settings")
	address = daffy.db.get_value("Contact Us Settings", None, "address")
	if address:
		address = daffy.get_doc("Address", address)
		contact = daffy.get_doc("Contact Us Settings", "Contact Us Settings")
		for f in ("address_title", "address_line1", "address_line2", "city", "state", "country", "pincode"):
			contact.set(f, address.get(f))
		
		contact.save()