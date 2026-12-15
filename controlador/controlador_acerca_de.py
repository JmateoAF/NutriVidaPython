from PyQt6.QtCore import Qt

class ControladorAcercaDe:
    def __init__(self, vista):
        self.vista = vista

        self.vista.btnAceptar.clicked.connect(self.vista.close)

    def mostrar_acerca_de(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()
