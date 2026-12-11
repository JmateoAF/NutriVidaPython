from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

from src.guis.frm_acerca_de import Ui_frmAcercaDe
from vista.vista_base import LOGO, VistaBase


class VistaAcercaDe(VistaBase, Ui_frmAcercaDe):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        pixmap = QPixmap(LOGO)
        if not pixmap.isNull():
            self.lblLogo.setPixmap(
                pixmap.scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
