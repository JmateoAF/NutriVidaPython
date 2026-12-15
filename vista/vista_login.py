from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_login import Ui_frmLogin

class VistaLogin(QWidget, Ui_frmLogin):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def login_completo(self):
        if not self.txtUsuario.text().strip(): return self.advertir("Debe ingresar su usuario o cédula.", self.txtUsuario)
        if not self.txtContrasena.text(): return self.advertir("Debe ingresar su contraseña.", self.txtContrasena)

        return True

    def registro_completo(self):
        if not self.txtCedulaReg.text().strip(): return self.advertir("Debe ingresar la cédula.", self.txtCedulaReg)
        if not self.txtNombreReg.text().strip(): return self.advertir("Debe ingresar el nombre.", self.txtNombreReg)
        if self.cmbSexoReg.currentIndex() == 0: return self.advertir("Debe seleccionar el sexo.", self.cmbSexoReg)
        if not self.txtContrasenaReg.text(): return self.advertir("Debe ingresar la contraseña.", self.txtContrasenaReg)
        if not self.txtConfirmarContrasena.text(): return self.advertir("Debe confirmar la contraseña.", self.txtConfirmarContrasena)

        return True

    def advertir(self, mensaje, campo):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        campo.setFocus()

        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, texto):
        QMessageBox.critical(self, titulo, texto)
