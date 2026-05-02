from __future__ import unicode_literals
import daffy
from daffy import _

class StudentNotInGroupError(daffy.ValidationError): pass

def validate_student_belongs_to_group(student, student_group):
	groups = daffy.db.get_all('Student Group Student', ['parent'], dict(student = student, active=1))
	if not student_group in [d.parent for d in groups]:
		daffy.throw(_('Student {0} does not belong to group {1}').format(daffy.bold(student), daffy.bold(student_group)),
			StudentNotInGroupError)
