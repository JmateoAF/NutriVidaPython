from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap

from src.guis.main_window_usuario import Ui_MainWindowUsuario
from vista.vista_base import LOGO, ruta_imagen


class VistaPrincipalUsuario(QtWidgets.QMainWindow, Ui_MainWindowUsuario):
    def __init__(self, persona, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        pixmap = QPixmap(LOGO)
        if not pixmap.isNull():
            self.lblLogo.setPixmap(
                pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )

        self.lblBienvenida.setText(f"Bienvenido, {persona.nombre}. Use el menú o la barra de herramientas.")
        self.statusbar.showMessage(f"Sesión iniciada como Usuario: {persona.nombre} ({persona.cedula})")

        self.actMiPerfil.setIcon(QIcon(ruta_imagen("ic_perfil.png")))
        self.actConsumo.setIcon(QIcon(ruta_imagen("ic_consumo.png")))
        self.actReportes.setIcon(QIcon(ruta_imagen("ic_reportes.png")))
        self.actAcercaDe.setIcon(QIcon(ruta_imagen("ic_acerca.png")))
        self.actCerrarSesion.setIcon(QIcon(ruta_imagen("ic_cerrar_sesion.png")))

        self.move(self.screen().availableGeometry().center() - self.rect().center())
