import daffy
from accu360.setup.install import create_default_energy_point_rules

def execute():
	daffy.reload_doc('social', 'doctype', 'energy_point_rule')
	create_default_energy_point_rules()