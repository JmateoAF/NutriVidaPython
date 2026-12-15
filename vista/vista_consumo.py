from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_consumo import Ui_frmConsumo

class VistaConsumo(QWidget, Ui_frmConsumo):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.dtFecha.setDate(QDate.currentDate())
        self.dtFecha.setMaximumDate(QDate.currentDate())
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def campos_completos(self):
        if self.cmbPersona.currentData() is None: return self.advertir("Debe seleccionar una persona.", self.cmbPersona)
        if self.cmbTipoComida.currentIndex() == 0: return self.advertir("Debe seleccionar el tipo de comida.", self.cmbTipoComida)
        if self.cmbAlimento.currentData() is None: return self.advertir("Debe seleccionar un alimento.", self.cmbAlimento)

        return True

    def advertir(self, mensaje, campo):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        campo.setFocus()

        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, texto):
        QMessageBox.critical(self, titulo, texto)
