# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals

import daffy
from accu360.setup.install import create_default_cash_flow_mapper_templates


def execute():
    daffy.reload_doc('accounts', 'doctype', daffy.scrub('Cash Flow Mapping'))
    daffy.reload_doc('accounts', 'doctype', daffy.scrub('Cash Flow Mapper'))
    daffy.reload_doc('accounts', 'doctype', daffy.scrub('Cash Flow Mapping Template Details'))

    create_default_cash_flow_mapper_templates()
