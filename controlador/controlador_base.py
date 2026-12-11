import pickle

from PyQt6.QtCore import Qt

class ControladorBase:
    """Comportamiento común: modelo + vista, mostrar la ventana como modal y guardar los datos."""

    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista
        if hasattr(self.vista, "btnSalir"):
            self.vista.btnSalir.clicked.connect(self.vista.close)

    def mostrar(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        if hasattr(self.vista, "centrar"):
            self.vista.centrar()
        self.vista.show()

    def guardar_datos(self):
        try:
            self.modelo.serializar_datos()
        except (OSError, pickle.PickleError):
            self.vista.critico("Error", "No fue posible guardar la información.")
            return False
        return True
