# REALIZADO POR: JOSTIN AUCANCELA Y JOSÉ TENESACA

import sys

from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt

from controlador.controlador_login import ControladorLogin
from modelo.sistema_nutricional import SistemaNutricional
from vista.vista_login import VistaLogin

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    if hasattr(app.styleHints(), "setColorScheme"):
        app.styleHints().setColorScheme(Qt.ColorScheme.Light)

    modelo = SistemaNutricional()
    modelo.deserializar_datos()
    vista = VistaLogin()
    controlador = ControladorLogin(modelo, vista)
    controlador.iniciar()

    sys.exit(app.exec())
