from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_mi_perfil import Ui_frmMiPerfil

class VistaMiPerfil(QWidget, Ui_frmMiPerfil):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.txtCedula.setReadOnly(True)
        self.dtFechaInicio.setDate(QDate.currentDate())
        self.dtFechaRegistro.setDate(QDate.currentDate())
        self.dtFechaRegistro.setMaximumDate(QDate.currentDate())
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def campos_completos(self):
        if not self.txtNombre.text().strip(): return self.advertir("Debe ingresar el nombre.", self.txtNombre)
        if self.cmbSexo.currentIndex() == 0: return self.advertir("Debe seleccionar el sexo.", self.cmbSexo)
        if self.cmbTipoObjetivo.currentIndex() == 0: return self.advertir("Debe seleccionar el tipo de objetivo.", self.cmbTipoObjetivo)

        return True

    def advertir(self, mensaje, campo):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        campo.setFocus()

        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, texto):
        QMessageBox.critical(self, titulo, texto)
