import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHeaderView, QMessageBox, QTableWidgetItem, QWidget

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_IMAGENES = os.path.join(RAIZ, "src", "imagenes")


def ruta_imagen(nombre_archivo):
    return os.path.join(CARPETA_IMAGENES, nombre_archivo)


LOGO = ruta_imagen("logo_nutrivida.png")


class VistaBase(QWidget):
    """Mensajes y utilidades comunes a todas las ventanas."""

    def centrar(self):
        pantalla = self.screen()
        if pantalla is not None:
            centro = pantalla.availableGeometry().center()
            self.move(centro - self.rect().center())

    def advertir(self, mensaje, campo=None):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        self.enfocar(campo)
        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, mensaje):
        QMessageBox.critical(self, titulo, mensaje)

    def preguntar(self, titulo, mensaje):
        return QMessageBox.question(self, titulo, mensaje) == QMessageBox.StandardButton.Yes

    def enfocar(self, nombre_campo):
        campo = getattr(self, nombre_campo, None) if nombre_campo else None
        if campo is not None:
            campo.setFocus()

    @staticmethod
    def configurar_tabla(tabla, encabezados, ajustar_contenido=False):
        tabla.setColumnCount(len(encabezados))
        tabla.setHorizontalHeaderLabels(encabezados)
        modo = QHeaderView.ResizeMode.ResizeToContents if ajustar_contenido else QHeaderView.ResizeMode.Stretch
        tabla.horizontalHeader().setSectionResizeMode(modo)
        if ajustar_contenido:
            tabla.horizontalHeader().setStretchLastSection(True)

    @staticmethod
    def llenar_tabla(tabla, filas):
        tabla.clearContents()
        tabla.setRowCount(len(filas))
        for fila, valores in enumerate(filas):
            for columna, valor in enumerate(valores):
                celda = QTableWidgetItem(str(valor))
                if not isinstance(valor, str):
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                tabla.setItem(fila, columna, celda)

    @staticmethod
    def cargar_combo(combo, elementos, texto_inicial="Seleccione..."):
        combo.clear()
        combo.addItem(texto_inicial, None)
        for texto, dato in elementos:
            combo.addItem(texto, dato)
