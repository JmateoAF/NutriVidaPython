from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap

from src.guis.main_window_admin import Ui_MainWindowAdmin

class VistaPrincipalAdmin(QtWidgets.QMainWindow, Ui_MainWindowAdmin):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.lblLogo.setPixmap(QPixmap("src/imagenes/logo_nutrivida.png").scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

        self.actPersonas.setIcon(QIcon("src/imagenes/ic_personas.png"))
        self.actAlimentos.setIcon(QIcon("src/imagenes/ic_alimentos.png"))
        self.actReportes.setIcon(QIcon("src/imagenes/ic_reportes.png"))
        self.actAcercaDe.setIcon(QIcon("src/imagenes/ic_acerca.png"))
        self.actCerrarSesion.setIcon(QIcon("src/imagenes/ic_cerrar_sesion.png"))
        self.move(self.screen().availableGeometry().center() - self.rect().center())
