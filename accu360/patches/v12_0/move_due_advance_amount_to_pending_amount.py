# Copyright (c) 2019, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
    ''' Move from due_advance_amount to pending_amount '''

    if daffy.db.has_column("Employee Advance", "due_advance_amount"):
        daffy.db.sql(''' UPDATE `tabEmployee Advance` SET pending_amount=due_advance_amount ''')
