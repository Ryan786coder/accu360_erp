# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cint
from accu360.stock.stock_balance import repost

def execute():
	if cint(daffy.db.get_value("Stock Settings", None, "allow_negative_stock")):
		repost(only_actual=True)