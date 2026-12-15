import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QMessageBox

from src.guis.frm_reportes import Ui_frmReportes

class VistaReportes(QWidget, Ui_frmReportes):
    def __init__(self, parent= None):
        super().__init__(parent)
        self.setupUi(self)

        self.dtFechaInicio.setDate(QDate.currentDate().addMonths(-1))
        self.dtFechaFin.setDate(QDate.currentDate())
        self.lblGrafica.setMinimumSize(380, 340)
        self.lblGrafica.setVisible(False)
        self.move(self.screen().availableGeometry().center() - self.rect().center())

    def seleccionar_opcion(self, indice):
        self.cmbReporte.setCurrentIndex(indice + 1)

    def mostrar_figura(self, figura):
        buffer = io.BytesIO()
        figura.savefig(buffer, format="png", dpi=100)
        plt.close(figura)

        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue())

        self.lblGrafica.setPixmap(pixmap)
        self.lblGrafica.setVisible(True)

    def dibujar_grafica_circular(self, datos, titulo=""):
        etiquetas = [etiqueta for etiqueta, valor in datos.items() if valor > 0]
        valores = [valor for valor in datos.values() if valor > 0]

        if not valores: return self.limpiar_grafica()

        figura = plt.figure(figsize=(3.8, 3.4), dpi=100)
        plt.pie(valores, labels=etiquetas, autopct="%1.1f%%", startangle=90)
        plt.title(titulo, fontsize=10)
        plt.tight_layout()
        self.mostrar_figura(figura)

        return None

    def dibujar_grafica_barras(self, etiquetas, valores, titulo="", etiqueta_y=""):
        if not etiquetas or not valores: return self.limpiar_grafica()

        figura = plt.figure(figsize=(3.8, 3.4), dpi=100)
        plt.bar(etiquetas, valores)
        plt.title(titulo, fontsize=10)
        plt.ylabel(etiqueta_y)
        plt.xticks(rotation=20, ha="right", fontsize=8)
        plt.tight_layout()
        self.mostrar_figura(figura)

        return None

    def limpiar_grafica(self):
        self.lblGrafica.clear()
        self.lblGrafica.setVisible(False)

    def advertir(self, mensaje, campo):
        QMessageBox.warning(self, "Datos incorrectos", mensaje)
        campo.setFocus()

        return False

    def informar(self, titulo, mensaje):
        QMessageBox.information(self, titulo, mensaje)

    def critico(self, titulo, texto):
        QMessageBox.critical(self, titulo, texto)
