import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QPixmap

from src.guis.frm_reportes import Ui_frmReportes
from vista.vista_base import VistaBase


class VistaReportes(VistaBase, Ui_frmReportes):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.dtFechaInicio.setDate(QDate.currentDate().addMonths(-1))
        self.dtFechaFin.setDate(QDate.currentDate())
        self.lblGrafica.setMinimumSize(380, 340)
        self.lblGrafica.setVisible(False)

    def cargar_reportes(self, titulos):
        elementos = []
        for i, titulo in enumerate(titulos):
            elementos.append((titulo, i))
        self.cargar_combo(self.cmbReporte, elementos)

    def cargar_personas(self, personas):
        elementos = []
        for p in personas:
            elementos.append((f"{p.cedula} - {p.nombre}", p.cedula))
        self.cargar_combo(self.cmbPersona, elementos)

    def ocultar_selector_persona(self):
        self.lblPersona.setVisible(False)
        self.cmbPersona.setVisible(False)

    def seleccionar_opcion(self, indice):
        self.cmbReporte.setCurrentIndex(indice + 1)

    def opcion_actual(self):
        return self.cmbReporte.currentData()

    def configurar_parametros(self, usa_persona, usa_inicio, usa_fin):
        self.cmbPersona.setEnabled(usa_persona)
        self.lblPersona.setEnabled(usa_persona)
        self.dtFechaInicio.setEnabled(usa_inicio)
        self.lblFechaInicio.setEnabled(usa_inicio)
        self.dtFechaFin.setEnabled(usa_fin)
        self.lblFechaFin.setEnabled(usa_fin)

    def capturar_parametros(self):
        return self.cmbPersona.currentData(), self.dtFechaInicio.date().toPyDate(), self.dtFechaFin.date().toPyDate()

    def mostrar_resultados(self, encabezados, filas, resumen):
        self.configurar_tabla(self.tblResultados, encabezados, True)
        self.llenar_tabla(self.tblResultados, filas)
        self.lblResumen.setText(resumen)

    def _mostrar_figura(self, figura):
        buffer = io.BytesIO()
        figura.savefig(buffer, format="png", dpi=100)
        plt.close(figura)
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue())
        self.lblGrafica.setPixmap(pixmap)
        self.lblGrafica.setVisible(True)

    def dibujar_grafica_circular(self, datos, titulo=""):
        etiquetas = []
        valores = []
        for etiqueta, valor in datos.items():
            if valor > 0:
                etiquetas.append(etiqueta)
                valores.append(valor)
        if not valores:
            self.limpiar_grafica()
            return

        figura = plt.figure(figsize=(3.8, 3.4), dpi=100)
        plt.pie(valores, labels=etiquetas, autopct="%1.1f%%", startangle=90)
        plt.title(titulo, fontsize=10)
        plt.tight_layout()
        self._mostrar_figura(figura)

    def dibujar_grafica_barras(self, etiquetas, valores, titulo="", etiqueta_y=""):
        if not etiquetas or not valores:
            self.limpiar_grafica()
            return

        figura = plt.figure(figsize=(3.8, 3.4), dpi=100)
        plt.bar(etiquetas, valores)
        plt.title(titulo, fontsize=10)
        plt.ylabel(etiqueta_y)
        plt.xticks(rotation=20, ha="right", fontsize=8)
        plt.tight_layout()
        self._mostrar_figura(figura)

    def limpiar_grafica(self):
        self.lblGrafica.clear()
        self.lblGrafica.setVisible(False)
