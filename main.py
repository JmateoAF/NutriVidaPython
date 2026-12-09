# REALIZADO POR: JOSTIN AUCANCELA Y JOSÉ TENESACA

import sys

from PyQt6 import QtWidgets

from controlador.controlador_principal import ControladorPrincipal
from modelo.sistema_nutricional import SistemaNutricional
from vista.vista_principal import VistaPrincipal

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    modelo = SistemaNutricional()
    modelo.deserializar_datos()  # Recupera lo guardado en la ejecución anterior
    vista = VistaPrincipal()
    controlador = ControladorPrincipal(modelo, vista)
    controlador.iniciar()

    sys.exit(app.exec())
