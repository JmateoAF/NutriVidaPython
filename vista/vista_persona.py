from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_persona import Ui_frmPersona

class VistaPersona(QWidget, Ui_frmPersona):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.dtFechaInicio.setDate(QDate.currentDate())
        self.dtFechaRegistro.setDate(QDate.currentDate())
        self.dtFechaRegistro.setMaximumDate(QDate.currentDate())
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def campos_completos(self):
        if not self.txtCedula.text().strip(): return self.advertir("Debe ingresar la cédula.", self.txtCedula)
        if not self.txtNombre.text().strip(): return self.advertir("Debe ingresar el nombre.", self.txtNombre)
        if self.cmbSexo.currentIndex() == 0: return self.advertir("Debe seleccionar el sexo.", self.cmbSexo)
        if self.cmbTipoObjetivo.currentIndex() == 0: return self.advertir("Debe seleccionar el tipo de objetivo.", self.cmbTipoObjetivo)

        return True

    def seguimiento_completo(self):
        if self.cmbPersonaSeguimiento.currentIndex() == 0: return self.advertir("Debe seleccionar una persona.", self.cmbPersonaSeguimiento)

        return True

    def advertir(self, mensaje, campo):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        campo.setFocus()

        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, texto):
        QMessageBox.critical(self, titulo, texto)

    def preguntar(self, titulo, mensaje):
        respuesta = QMessageBox.question(self, titulo, mensaje)

        return respuesta == QMessageBox.StandardButton.Yes
