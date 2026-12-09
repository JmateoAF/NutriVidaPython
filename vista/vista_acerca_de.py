from PyQt6.QtGui import QPixmap

from src.guis.frm_acerca_de import Ui_frmAcercaDe
from vista.vista_base import VistaBase
from vista.vista_principal import LOGO

class VistaAcercaDe(VistaBase, Ui_frmAcercaDe):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.lblLogo.setPixmap(QPixmap(LOGO).scaled(140, 140))
