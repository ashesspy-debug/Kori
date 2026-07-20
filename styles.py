# styles.py

ESTILO_MODO_OSCURO = """
    QMainWindow {
        background-color: #0f172a;
    }
    QGroupBox {
        color: #cbd5e1;
        font-weight: bold;
        border: 2px solid #1e293b;
        border-radius: 8px;
        margin-top: 12px;
        padding-top: 12px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }
    QLabel {
        color: #f8fafc;
    }
    QLineEdit, QComboBox {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 6px;
    }
    QListWidget {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 5px;
    }
    QListWidget::item:selected {
        background-color: #6366f1;
        color: white;
        border-radius: 4px;
    }
    QPushButton {
        background-color: #334155;
        color: #f8fafc;
        border: none;
        border-radius: 6px;
        padding: 8px 12px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #475569;
    }
    QTabWidget::pane {
        border: 1px solid #334155;
        background: #1e293b;
        border-radius: 6px;
    }
    QTabBar::tab {
        background: #1e293b;
        color: #94a3b8;
        padding: 8px 12px;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
    }
    QTabBar::tab:selected {
        background: #6366f1;
        color: white;
    }
"""