from modelo.persona import Persona
from src.guis.frm_login import Ui_frmLogin
from vista.vista_base import VistaBase


class VistaLogin(VistaBase, Ui_frmLogin):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.cmbSexoReg.addItems(Persona.SEXOS)
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def capturar_login(self):
        return {
            "usuario": self.txtUsuario.text().strip(),
            "contrasena": self.txtContrasena.text(),
        }

    def limpiar_login(self):
        self.txtUsuario.clear()
        self.txtContrasena.clear()
        self.txtUsuario.setFocus()

    def capturar_registro(self):
        return {
            "cedula": self.txtCedulaReg.text().strip(),
            "nombre": self.txtNombreReg.text().strip(),
            "edad": self.spnEdadReg.value(),
            "estatura": self.dspnEstaturaReg.value(),
            "sexo": self.cmbSexoReg.currentText() if self.cmbSexoReg.currentIndex() > 0 else "",
            "contrasena": self.txtContrasenaReg.text(),
            "confirmar": self.txtConfirmarContrasena.text(),
        }

    def limpiar_registro(self):
        self.txtCedulaReg.clear()
        self.txtNombreReg.clear()
        self.spnEdadReg.setValue(20)
        self.dspnEstaturaReg.setValue(1.70)
        self.cmbSexoReg.setCurrentIndex(0)
        self.txtContrasenaReg.clear()
        self.txtConfirmarContrasena.clear()
        self.txtCedulaReg.setFocus()

    def mostrar_pestana_login(self, usuario=""):
        self.tabLogin.setCurrentIndex(0)
        self.txtUsuario.setText(usuario)
        self.txtContrasena.clear()
        if usuario:
            self.txtContrasena.setFocus()
        else:
            self.txtUsuario.setFocus()
