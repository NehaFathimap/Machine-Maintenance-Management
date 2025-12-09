import frappe



def create_employee(doc, method):
    """
    Automatically create a Frappe User when a new Employee is created,
    including role and password.
    """
    if doc.personal_email and doc.role:
        if not frappe.db.exists("User", doc.personal_email):
            user = frappe.new_doc("User")
            user.email = doc.personal_email
            user.first_name = doc.first_name or doc.employee_name
            user.enabled = 1
            user.append("roles", {"role": doc.role})
            user.insert(ignore_permissions=True)
            frappe.db.commit()
            if getattr(doc, "password", None):
                user.new_password(doc.password)
                frappe.db.commit()

