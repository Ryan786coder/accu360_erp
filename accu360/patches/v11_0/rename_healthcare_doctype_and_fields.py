from __future__ import unicode_literals
import daffy
from daffy.model.rename_doc import rename_doc
from daffy.model.utils.rename_field import rename_field
from daffy.modules import scrub, get_doctype_module

field_rename_map = {
	"Patient Encounter": [
		["consultation_time", "encounter_time"],
		["consultation_date", "encounter_date"],
		["consultation_comment", "encounter_comment"],
		["physician", "practitioner"]
	],
	"Fee Validity": [
		["physician", "practitioner"]
	],
	"Lab Test": [
		["physician", "practitioner"]
	],
	"Patient Appointment": [
		["physician", "practitioner"],
		["referring_physician", "referring_practitioner"]
	],
	"Procedure Prescription": [
		["physician", "practitioner"]
	]
}

doc_rename_map = {
	"Physician Schedule Time Slot": "Healthcare Schedule Time Slot",
	"Physician Schedule": "Practitioner Schedule",
	"Physician Service Unit Schedule": "Practitioner Service Unit Schedule",
	"Consultation": "Patient Encounter",
	"Physician": "Healthcare Practitioner"
}

def execute():
	for dt in doc_rename_map:
		if daffy.db.exists('DocType', dt):
			rename_doc('DocType', dt, doc_rename_map[dt], force=True)

	for dn in field_rename_map:
		if daffy.db.exists('DocType', dn):
			daffy.reload_doc(get_doctype_module(dn), "doctype", scrub(dn))

	for dt, field_list in field_rename_map.items():
		if daffy.db.exists('DocType', dt):
			for field in field_list:
				if daffy.db.has_column(dt, field[0]):
					rename_field(dt, field[0], field[1])

	if daffy.db.exists('DocType', 'Practitioner Service Unit Schedule'):
		if daffy.db.has_column('Practitioner Service Unit Schedule', 'parentfield'):
			daffy.db.sql("""
				update `tabPractitioner Service Unit Schedule` set parentfield = 'practitioner_schedules'
				where parentfield = 'physician_schedules' and parenttype = 'Healthcare Practitioner'
			""")

	if daffy.db.exists("DocType", "Healthcare Practitioner"):
		daffy.reload_doc("healthcare", "doctype", "healthcare_practitioner")
		daffy.reload_doc("healthcare", "doctype", "practitioner_service_unit_schedule")
		if daffy.db.has_column('Healthcare Practitioner', 'physician_schedule'):
			for doc in daffy.get_all('Healthcare Practitioner'):
				_doc = daffy.get_doc('Healthcare Practitioner', doc.name)
				if _doc.physician_schedule:
					_doc.append('practitioner_schedules', {'schedule': _doc.physician_schedule})
					_doc.save()
