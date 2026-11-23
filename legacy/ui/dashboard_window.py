from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QFrame, QMessageBox, 
                               QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt
from core.database import SessionLocal
from core.models import Document
from ui.register_dialog import RegisterDialog
from ui.forward_dialog import ForwardDialog

class DashboardWindow(QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Records Management System - Dashboard")
        self.resize(1200, 750)
        self.setup_ui()
        self.load_dashboard_data()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- 1. SIDEBAR ---
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("background-color: #2c3e50; color: white;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(10)

        user_label = QLabel(f"👤 {self.current_user.full_name}")
        user_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        role_label = QLabel(f"Role: {self.current_user.role.name}")
        role_label.setStyleSheet("color: #bdc3c7;")
        
        sidebar_layout.addWidget(user_label)
        sidebar_layout.addWidget(role_label)
        sidebar_layout.addSpacing(30)

        self.btn_dashboard = QPushButton("📊 Dashboard")
        self.btn_register = QPushButton("📝 Register Document")
        self.btn_register.clicked.connect(self.open_register_form)
        self.btn_search = QPushButton("🔍 Search Records")
        self.btn_reports = QPushButton("📈 Reports & Excel")
        
        sidebar_btn_style = """
            QPushButton {
                text-align: left; padding: 10px; background-color: transparent; 
                border: none; font-size: 14px;
            }
            QPushButton:hover { background-color: #34495e; border-radius: 5px; }
        """
        for btn in [self.btn_dashboard, self.btn_register, self.btn_search, self.btn_reports]:
            btn.setStyleSheet(sidebar_btn_style)
            btn.setCursor(Qt.PointingHandCursor)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        self.btn_logout = QPushButton("🚪 Logout")
        self.btn_logout.setStyleSheet("color: #e74c3c; text-align: left; padding: 10px; border: none; font-weight: bold;")
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        sidebar_layout.addWidget(self.btn_logout)

        # --- 2. MAIN CONTENT AREA ---
        content_area = QWidget()
        content_area.setStyleSheet("background-color: #ecf0f1;")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(40, 40, 40, 40)

        welcome_title = QLabel("Dashboard Overview")
        welcome_title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        content_layout.addWidget(welcome_title)
        
        content_layout.addSpacing(20)

        # KPI Cards
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(20)
        self.card_total, self.lbl_total = self.create_kpi_card("Total Documents", "0", "#3498db")
        self.card_incoming, self.lbl_incoming = self.create_kpi_card("Incoming", "0", "#2ecc71")
        self.card_pending, self.lbl_pending = self.create_kpi_card("Pending Action", "0", "#f1c40f")
        self.card_overdue, self.lbl_overdue = self.create_kpi_card("Overdue", "0", "#e74c3c")
        kpi_layout.addWidget(self.card_total)
        kpi_layout.addWidget(self.card_incoming)
        kpi_layout.addWidget(self.card_pending)
        kpi_layout.addWidget(self.card_overdue)
        content_layout.addLayout(kpi_layout)
        content_layout.addSpacing(30)

        # Table Title
        table_title = QLabel("Recent Documents (Double-click to Forward)")
        table_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        content_layout.addWidget(table_title)
        content_layout.addSpacing(10)

        # --- 3. DATA TABLE ---
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Reference", "Title", "Current Dept", "Direction", "Status", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; border-radius: 5px; border: 1px solid #bdc3c7; }
            QHeaderView::section { background-color: #ecf0f1; padding: 5px; font-weight: bold; border: none; }
        """)
        self.table.doubleClicked.connect(self.handle_forward)
        content_layout.addWidget(self.table)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area)

    def create_kpi_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"QFrame {{ background-color: white; border-radius: 8px; border-left: 5px solid {color}; }}")
        card_layout = QVBoxLayout(card)
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #7f8c8d; font-size: 14px; font-weight: bold;")
        value_label = QLabel(value)
        value_label.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold;")
        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        return card, value_label

    def load_dashboard_data(self):
        session = SessionLocal()
        try:
            self.lbl_total.setText(str(session.query(Document).count()))
            self.lbl_incoming.setText(str(session.query(Document).filter(Document.direction == 'incoming').count()))
            self.lbl_pending.setText(str(session.query(Document).filter(Document.status == 'pending_action').count()))
            self.lbl_overdue.setText("0")
            
            documents = session.query(Document).order_by(Document.id.desc()).limit(10).all()
            self.table.setRowCount(len(documents))
            for row, doc in enumerate(documents):
                item_ref = QTableWidgetItem(doc.reference_number)
                item_ref.setData(Qt.UserRole, doc.id) 
                self.table.setItem(row, 0, item_ref)
                
                self.table.setItem(row, 1, QTableWidgetItem(doc.title))
                
                dept_name = doc.department.name if doc.department else "Unassigned"
                self.table.setItem(row, 2, QTableWidgetItem(dept_name))
                
                direction_item = QTableWidgetItem(doc.direction.capitalize())
                if doc.direction == 'incoming':
                    direction_item.setForeground(Qt.green)
                else:
                    direction_item.setForeground(Qt.blue)
                self.table.setItem(row, 3, direction_item)
                
                self.table.setItem(row, 4, QTableWidgetItem(doc.status.replace('_', ' ').title()))
                self.table.setItem(row, 5, QTableWidgetItem(doc.created_at.strftime("%Y-%m-%d")))

        except Exception as e:
            print(f"Error loading dashboard data: {e}")
        finally:
            session.close()

    def open_register_form(self):
        dialog = RegisterDialog(self.current_user, self)
        if dialog.exec():
            self.load_dashboard_data()

    def handle_forward(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return

        item = self.table.item(selected_row, 0)
        doc_id = item.data(Qt.UserRole)

        session = SessionLocal()
        try:
            document = session.query(Document).filter(Document.id == doc_id).first()
            if document:
                dialog = ForwardDialog(document, self.current_user, self)
                if dialog.exec():
                    self.load_dashboard_data()
        finally:
            session.close()