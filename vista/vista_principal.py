import os

from PyQt6 import QtWidgets
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QStyle

from src.guis.main_window import Ui_MainWindow

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(RAIZ, "src", "imagenes", "logo.svg")

class VistaPrincipal(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.lblLogo.setPixmap(QPixmap(LOGO))
        self.statusbar.showMessage("Listo")

        # Íconos estándar de Qt para la barra de herramientas
        estilo = self.style()
        iconos = {
            self.actPersonas: QStyle.StandardPixmap.SP_FileDialogDetailedView,
            self.actAlimentos: QStyle.StandardPixmap.SP_DirIcon,
            self.actConsumo: QStyle.StandardPixmap.SP_FileDialogNewFolder,
            self.actReportes: QStyle.StandardPixmap.SP_FileDialogContentsView,
            self.actSalir: QStyle.StandardPixmap.SP_DialogCloseButton,
        }
        for accion, icono in iconos.items():
            accion.setIcon(estilo.standardIcon(icono))
        self.move(self.screen().availableGeometry().center() - self.rect().center())  # Centrado
