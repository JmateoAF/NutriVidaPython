from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap

from src.guis.main_window_admin import Ui_MainWindowAdmin
from vista.vista_base import LOGO, ruta_imagen


class VistaPrincipalAdmin(QtWidgets.QMainWindow, Ui_MainWindowAdmin):
    def __init__(self, administrador, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        pixmap = QPixmap(LOGO)
        if not pixmap.isNull():
            self.lblLogo.setPixmap(
                pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )

        self.lblBienvenida.setText(f"Bienvenido, {administrador.nombre} ({administrador.cargo}).")
        self.statusbar.showMessage(f"Sesión iniciada como Administrador: {administrador.usuario}")

        self.actPersonas.setIcon(QIcon(ruta_imagen("ic_personas.png")))
        self.actAlimentos.setIcon(QIcon(ruta_imagen("ic_alimentos.png")))
        self.actReportes.setIcon(QIcon(ruta_imagen("ic_reportes.png")))
        self.actAcercaDe.setIcon(QIcon(ruta_imagen("ic_acerca.png")))
        self.actCerrarSesion.setIcon(QIcon(ruta_imagen("ic_cerrar_sesion.png")))

        self.move(self.screen().availableGeometry().center() - self.rect().center())
