import daffy

def execute():
	daffy.db.sql("""UPDATE `tabUser` SET `home_settings` = REPLACE(`home_settings`, 'Accounting', 'Accounts')""")
	daffy.cache().delete_key('home_settings')