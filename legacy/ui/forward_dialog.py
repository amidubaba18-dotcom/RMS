from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QComboBox, QTextEdit, QPushButton, 
                               QMessageBox, QFormLayout)
from PySide6.QtCore import Qt
from core.database import SessionLocal
from core.models import Department, User, DocumentMovement

class ForwardDialog(QDialog):
    def __init__(self, document, current_user, parent=None):
        super().__init__(parent)
        self.document = document
        self.current_user = current_user
        self.setWindowTitle(f"Forward Document: {document.reference_number}")
        self.resize(450, 400)
        self.setup_ui()
        self.load_departments()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Forward to Department")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        self.combo_department = QComboBox()
        self.combo_department.currentIndexChanged.connect(self.load_officers)
        form_layout.addRow("To Department:", self.combo_department)

        self.combo_officer = QComboBox()
        form_layout.addRow("To Officer:", self.combo_officer)

        self.input_action = QTextEdit()
        self.input_action.setPlaceholderText("e.g., Forwarded for review, Sent for approval...")
        self.input_action.setFixedHeight(80)
        form_layout.addRow("Action/Remarks:", self.input_action)

        layout.addLayout(form_layout)
        layout.addStretch()

        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        
        self.btn_forward = QPushButton("Forward Document")
        self.btn_forward.setStyleSheet("background-color: #e67e22; color: white; padding: 10px; font-weight: bold; border-radius: 4px;")
        self.btn_forward.clicked.connect(self.save_movement)

        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_forward)
        layout.addLayout(btn_layout)

    def load_departments(self):
        """Load ALL departments except the current one."""
        session = SessionLocal()
        try:
            # Query all departments except the current one
            departments = session.query(Department).filter(Department.id != self.document.department_id).all()
            for d in departments:
                self.combo_department.addItem(d.name, d.id)
            
            if self.combo_department.count() == 0:
                self.combo_department.addItem("No other departments available", None)
        finally:
            session.close()

    def load_officers(self):
        """Load users belonging to the selected department."""
        self.combo_officer.clear()
        dept_id = self.combo_department.currentData()
        
        if not dept_id:
            return

        session = SessionLocal()
        try:
            # Query users for the chosen department
            officers = session.query(User).filter(User.department_id == dept_id, User.is_active == True).all()
            for o in officers:
                self.combo_officer.addItem(o.full_name, o.id)
                
            if not officers:
                self.combo_officer.addItem("No active officers in this dept", None)
        finally:
            session.close()

    def save_movement(self):
        to_dept_id = self.combo_department.currentData()
        to_officer_id = self.combo_officer.currentData()
        remarks = self.input_action.toPlainText().strip()

        if not to_dept_id or not to_officer_id:
            QMessageBox.warning(self, "Error", "Please select a valid department and officer.")
            return

        if not remarks:
            QMessageBox.warning(self, "Error", "Please provide an action or remark.")
            return

        session = SessionLocal()
        try:
            # Create the movement record
            movement = DocumentMovement(
                document_id=self.document.id,
                from_department_id=self.document.department_id,
                to_department_id=to_dept_id,
                from_user_id=self.current_user.id,
                to_user_id=to_officer_id,
                action_taken=remarks,
                remarks="Forwarded via UI"
            )
            session.add(movement)

            # Update the document's current location and status
            self.document.department_id = to_dept_id
            self.document.responsible_officer_id = to_officer_id
            self.document.status = 'in_transit'

            session.commit()
            QMessageBox.information(self, "Success", "Document forwarded successfully!")
            self.accept()
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, "Error", f"Failed to forward: {e}")
        finally:
            session.close()