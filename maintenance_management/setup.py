from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
import frappe
from frappe import _
def after_install():
	#Creating BEAMS specific custom fields
	create_custom_fields(get_employee_custom_fields(), ignore_validate=True)
	
def after_migrate():
	after_install()	
	
def before_uninstall():
	delete_custom_fields(get_employee_custom_fields())
	
def delete_custom_fields(custom_fields: dict):
	'''
	Method to Delete custom fields
	args:
		custom_fields: a dict like `{'Task': [{fieldname: 'your_fieldname', ...}]}`
	'''
	for doctype, fields in custom_fields.items():
		frappe.db.delete(
			"Custom Field",
			{
				"fieldname": ("in", [field["fieldname"] for field in fields]),
				"dt": doctype,
			},
		)
		frappe.clear_cache(doctype=doctype)
		
def get_employee_custom_fields():
	'''
	Custom fields that need to be added to the HD Ticket Type DocType
	'''
	return {
		"Employee": [
			{
				"fieldname": "role",
				"fieldtype": "Link",
				"label": "Role",
				"options":"Role",
				"insert_after": "reports_to",
			},
			{
				"fieldname": "password",
				"fieldtype": "Password",
				"label": "Password",
				"insert_after": "branch",
			},
			
		]
	}