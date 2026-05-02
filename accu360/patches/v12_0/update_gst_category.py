from __future__ import unicode_literals
import daffy

def execute():

    company = daffy.get_all('Company', filters = {'country': 'India'})
    if not company:
        return

    daffy.db.sql(""" UPDATE `tabSales Invoice` set gst_category = 'Unregistered'
        where gst_category = 'Registered Regular'
        and ifnull(customer_gstin, '')=''
        and ifnull(billing_address_gstin,'')=''
    """)

    daffy.db.sql(""" UPDATE `tabPurchase Invoice` set gst_category = 'Unregistered'
        where gst_category = 'Registered Regular'
        and ifnull(supplier_gstin, '')=''
    """)