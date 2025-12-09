# Copyright (c) 2025, Neha fathima and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.desk.form.assign_to import add as add_assign
from frappe.utils.user import get_users_with_role



class MaintenanceLog(Document):


	def before_submit(self):
		if not self.technician:
			frappe.throw(_("A technician must be assigned before submitting this Maintenance Log."))


	def after_insert(self):
		self.create_todo_for_technician()	
		
	def create_todo_for_technician(self):
		if not self.technician:
			return
		technician_user = frappe.db.get_value(
			"Employee", 
			self.technician, 
			"user_id"
		)
		if not technician_user:
			frappe.throw(f"User is not set for the selected Technician <b>{self.technician}</b>.")
		description = (
			f"New Maintenance Log Created: <b>{self.name}</b>. "
			"Please review and take necessary actions."
		)
		if not frappe.db.exists(
			"ToDo", {
				"reference_name": self.name,
				"reference_type": "Maintenance Log",
				"allocated_to": technician_user
			}
		):
			add_assign({
				"assign_to": [technician_user],
				"doctype": "Maintenance Log",
				"name": self.name,
				"description": description
			})


	def on_update(self):
		'''
		Sends email notifications to technicians assigned to overdue Maintenance Logs.
		'''
		old_doc = self.get_doc_before_save()
		if old_doc and  old_doc.workflow_state != self.workflow_state:
			if self.workflow_state == "Closed":
				self.notify_technician_closed()



	def notify_technician_closed(self):
		'''
		Method triggered after the document is updated.
		Checks workflow changes.
		'''
		if not self.technician:
			return
		technician_user = frappe.db.get_value("Employee", self.technician, "user_id")
		if not technician_user:
			frappe.throw(f"User is not set for the selected Technician <b>{self.technician}</b>.")
		subject = f"Maintenance Task Closed - {self.name}"
		message = f"""
			<p>Hello,</p>
			<p>The maintenance task <b>{self.name}</b> has been marked as <b>Closed</b>.</p>
			<p>Thank you for your work!</p>
		"""
		frappe.sendmail(
			recipients=[technician_user],
			subject=subject,
			message=message
		)


	@frappe.whitelist()
	def send_overdue_maintenance_email():
		"""
		Sends weekly overdue maintenance tasks to each technician (No SQL).
		"""
		overdue_tasks = frappe.get_all(
			"Maintenance Log",
			filters={"status": "Overdue", "technician": ["!=", None]},
			fields=["name", "machine", "posting_date", "technician"]
		)
		if not overdue_tasks:
			return
		technician_tasks = {}
		for task in overdue_tasks:
			technician_tasks.setdefault(task["technician"], []).append(task)
		for technician, tasks in technician_tasks.items():
			user_email = frappe.db.get_value("Employee", technician, "user_id")
			if not user_email:
				continue
			html_table = """
				<br><b>List of Overdue Maintenance Tasks:</b><br><br>
				<table border="1" cellpadding="5">
					<tr><th>Task ID</th><th>Machine</th><th>Date</th></tr>
			"""

			for t in tasks:
				html_table += f"<tr><td>{t['name']}</td><td>{t['machine']}</td><td>{t['posting_date']}</td></tr>"

			html_table += "</table><br>"

			# Send Email
			subject = "Weekly Reminder: Overdue Maintenance Tasks"
			message = f"""
				Dear Technician,<br><br>
				You have the following overdue maintenance tasks pending:<br>
				{html_table}
				Kindly complete them as soon as possible.<br><br>
				Regards,<br><b>Maintenance Team</b>
			"""

			frappe.sendmail(
				recipients=[user_email],
				subject=subject,
				message=message
			)
