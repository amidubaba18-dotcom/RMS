import sys
from PySide6.QtWidgets import QApplication
from ui.login_window import LoginWindow
from ui.dashboard_window import DashboardWindow

# Global reference to windows so they don't get garbage collected
dashboard_window = None
login_window = None

def on_login_success(user):
    global dashboard_window, login_window
    
    # Create and show the dashboard
    dashboard_window = DashboardWindow(user)
    dashboard_window.show()
    
    # Close the login window
    if login_window:
        login_window.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    login_window = LoginWindow()
    login_window.login_successful.connect(on_login_success)
    
    login_window.show()
    sys.exit(app.exec())