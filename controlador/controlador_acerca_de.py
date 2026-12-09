from controlador.controlador_base import ControladorBase

class ControladorAcercaDe(ControladorBase):
    def __init__(self, vista):
        super().__init__(None, vista)
        self.vista.btnAceptar.clicked.connect(self.vista.close)
