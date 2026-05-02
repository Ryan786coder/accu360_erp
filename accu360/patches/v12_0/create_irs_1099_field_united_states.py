from __future__ import unicode_literals
import daffy
from accu360.regional.united_states.setup import make_custom_fields

def execute():
    company = daffy.get_all('Company', filters = {'country': 'United States'})
    if not company:
        return

    make_custom_fields()