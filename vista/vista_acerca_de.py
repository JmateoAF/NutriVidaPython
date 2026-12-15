from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget

from src.guis.frm_acerca_de import Ui_frmAcercaDe

class VistaAcercaDe(QWidget, Ui_frmAcercaDe):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.lblLogo.setPixmap(QPixmap("src/imagenes/logo_nutrivida.png").scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.move(self.screen().availableGeometry().center() - self.rect().center())
