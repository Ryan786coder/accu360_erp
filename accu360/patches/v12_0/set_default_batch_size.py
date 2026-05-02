import daffy


def execute():
    daffy.reload_doc("manufacturing", "doctype", "bom_operation")
    daffy.reload_doc("manufacturing", "doctype", "work_order_operation")

    daffy.db.sql("""
        UPDATE
            `tabBOM Operation` bo
        SET
            bo.batch_size = 1
    """)
    daffy.db.sql("""
        UPDATE
            `tabWork Order Operation` wop
        SET
            wop.batch_size = 1
    """)
