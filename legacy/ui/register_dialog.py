from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QComboBox, QTextEdit, QPushButton, 
                               QMessageBox, QFormLayout)
from PySide6.QtCore import Qt
from core.database import SessionLocal
from core.models import DocumentType, Classification, Department
from core.document_service import DocumentService

class RegisterDialog(QDialog):
    def __init__(self, current_user, parent=None):
        super().__init__(parent)
        self.current_user = current_user
        self.setWindowTitle("Register New Document")
        self.resize(500, 600)
        self.setup_ui()
        self.load_dropdowns()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title = QLabel("Register Document")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        # Form Layout
        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # 1. Direction
        self.combo_direction = QComboBox()
        self.combo_direction.addItems(["incoming", "outgoing"])
        form_layout.addRow("Direction:", self.combo_direction)

        # 2. Title
        self.input_title = QLineEdit()
        self.input_title.setPlaceholderText("Enter document title...")
        form_layout.addRow("Title:", self.input_title)

        # 3. Sender/Recipient (Dynamic based on direction)
        self.input_sender = QLineEdit()
        self.input_sender.setPlaceholderText("Enter sender name...")
        self.label_sender = QLabel("Sender:")
        form_layout.addRow(self.label_sender, self.input_sender)

        # 4. Document Type
        self.combo_type = QComboBox()
        form_layout.addRow("Document Type:", self.combo_type)

        # 5. Classification
        self.combo_classification = QComboBox()
        form_layout.addRow("Classification:", self.combo_classification)

        # 6. Department
        self.combo_department = QComboBox()
        form_layout.addRow("Assign to Department:", self.combo_department)

        # 7. Description
        self.input_description = QTextEdit()
        self.input_description.setPlaceholderText("Optional remarks or description...")
        self.input_description.setFixedHeight(80)
        form_layout.addRow("Description:", self.input_description)

        layout.addLayout(form_layout)

        # Connect signal to change Sender label to Recipient if outgoing is selected
        self.combo_direction.currentTextChanged.connect(self.toggle_direction)

        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setStyleSheet("padding: 10px;")
        self.btn_cancel.clicked.connect(self.reject)
        
        self.btn_save = QPushButton("Save Document")
        self.btn_save.setStyleSheet("background-color: #27ae60; color: white; padding: 10px; font-weight: bold; border-radius: 4px;")
        self.btn_save.clicked.connect(self.save_document)

        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

    def load_dropdowns(self):
        """Fetches document types, classifications, and departments from the DB."""
        session = SessionLocal()
        try:
            # Load Document Types
            types = session.query(DocumentType).all()
            for t in types:
                self.combo_type.addItem(t.name, t.id)

            # Load Classifications
            classifications = session.query(Classification).all()
            for c in classifications:
                self.combo_classification.addItem(c.name, c.id)

            # Load Departments
            departments = session.query(Department).all()
            for d in departments:
                self.combo_department.addItem(d.name, d.id)
                
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"Could not load form data: {e}")
        finally:
            session.close()

    def toggle_direction(self, direction):
        """Changes the label from Sender to Recipient based on direction."""
        if direction == "outgoing":
            self.label_sender.setText("Recipient:")
            self.input_sender.setPlaceholderText("Enter recipient name...")
        else:
            self.label_sender.setText("Sender:")
            self.input_sender.setPlaceholderText("Enter sender name...")

    def save_document(self):
        """Validates input and saves to the database."""
        title = self.input_title.text().strip()
        
        if not title:
            QMessageBox.warning(self, "Validation Error", "Document title is required.")
            return

        direction = self.combo_direction.currentText()
        sender_recipient = self.input_sender.text().strip()
        
        # Prepare data dictionary
        data = {
            'direction': direction,
            'title': title,
            'sender': sender_recipient if direction == 'incoming' else None,
            'recipient': sender_recipient if direction == 'outgoing' else None,
            'document_type_id': self.combo_type.currentData(),
            'classification_id': self.combo_classification.currentData(),
            'department_id': self.combo_department.currentData(),
            'responsible_officer_id': self.current_user.id, # Assign to current user for now
            'description': self.input_description.toPlainText().strip()
        }

        session = SessionLocal()
        try:
            # Call the service we built in Phase 3
            new_doc, error = DocumentService.register_document(
                session, data, current_user_id=self.current_user.id
            )
            
            if error:
                QMessageBox.critical(self, "Save Failed", error)
            else:
                QMessageBox.information(self, "Success", f"Document registered successfully!\nReference: {new_doc.reference_number}")
                self.accept() # Closes the dialog successfully
        finally:
            session.close()