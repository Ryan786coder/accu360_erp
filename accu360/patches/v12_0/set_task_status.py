import daffy

def execute():
    daffy.reload_doctype('Task')

    # add "Completed" if customized
    for doctype in ('Task'):
        property_setter_name = daffy.db.exists('Property Setter', dict(doc_type = doctype, field_name = 'status', property = 'options'))
        if property_setter_name:
            property_setter = daffy.get_doc('Property Setter', property_setter_name)
            if not "Completed" in property_setter.value:
                property_setter.value = property_setter.value + '\nCompleted'
                property_setter.save()

    # renamed default status to Completed as status "Closed" is ambiguous
    daffy.db.sql('update tabTask set status = "Completed" where status = "Closed"')