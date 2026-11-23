from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, 
                               QPushButton, QMessageBox)
from PySide6.QtCore import Qt, Signal
from core.database import SessionLocal
from core.auth_service import AuthService

class LoginWindow(QWidget):
    # This signal will tell the main app that login was successful
    login_successful = Signal(object) 

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - Records System")
        self.resize(350, 250)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title = QLabel("System Login")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)

        # Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password) # Hides the text
        layout.addWidget(self.password_input)

        # Login Button
        self.login_btn = QPushButton("Login")
        self.login_btn.setStyleSheet("background-color: #2b579a; color: white; padding: 8px; font-weight: bold;")
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter both username and password.")
            return

        session = SessionLocal()
        try:
            user, error = AuthService.login(session, username, password)
            
            if error:
                QMessageBox.critical(self, "Login Failed", error)
            else:
                # Success! Emit the signal with the user object
                self.login_successful.emit(user)
                self.close()
        finally:
            session.close()