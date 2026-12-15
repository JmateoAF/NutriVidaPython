from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_alimento import Ui_frmAlimento

class VistaAlimento(QWidget, Ui_frmAlimento):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbTipo.currentIndexChanged.connect(self.ajustar_tipo)
        self.ajustar_tipo()
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def ajustar_tipo(self):
        es_bebida = self.cmbTipo.currentText() == "Bebida"

        self.lblCantidad.setText("Mililitros:" if es_bebida else "Gramos:")
        self.chkEsAlcoholica.setEnabled(es_bebida)

        if not es_bebida: self.chkEsAlcoholica.setChecked(False)

    def campos_completos(self):
        if not self.txtCodigo.text().strip(): return self.advertir("Debe ingresar el código.", self.txtCodigo)
        if not self.txtNombre.text().strip(): return self.advertir("Debe ingresar el nombre.", self.txtNombre)
        if self.cmbTipo.currentIndex() == 0: return self.advertir("Debe seleccionar el tipo de alimento.", self.cmbTipo)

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
