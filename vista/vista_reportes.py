from PyQt6.QtCore import QDate, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap

from src.guis.frm_reportes import Ui_frmReportes
from vista.vista_base import VistaBase

class VistaReportes(VistaBase, Ui_frmReportes):
    PALETA = ["#1565c0", "#2e7d32", "#ef6c00", "#c62828", "#6a1b9a", "#00838f", "#9e9d24", "#5d4037"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.dtFechaInicio.setDate(QDate.currentDate().addMonths(-1))
        self.dtFechaFin.setDate(QDate.currentDate())

    # ---------------------------------------------------------------- selección del reporte
    def cargar_reportes(self, titulos):
        self.cargar_combo(self.cmbReporte, [(t, i) for i, t in enumerate(titulos)])

    def cargar_personas(self, personas):
        self.cargar_combo(self.cmbPersona, [(f"{p.cedula} - {p.nombre}", p.cedula) for p in personas])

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

    # ---------------------------------------------------------------- resultados
    def mostrar_resultados(self, encabezados, filas, resumen):
        self.configurar_tabla(self.tblResultados, encabezados, True)
        self.llenar_tabla(self.tblResultados, filas)
        self.lblResumen.setText(resumen)

    def dibujar_grafica_circular(self, datos, titulo=""):
        """datos = {etiqueta: valor}. Dibuja un gráfico circular con su leyenda en el QLabel lblGrafica."""
        datos = {k: v for k, v in datos.items() if v > 0}
        if not datos:
            self.lblGrafica.clear()
            return
        ancho, alto = 300, 340
        lienzo = QPixmap(ancho, alto)
        lienzo.fill(QColor("#fafafa"))
        pintor = QPainter(lienzo)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.setPen(QColor("#333333"))
        negrita = QFont("Segoe UI", 10)
        negrita.setBold(True)
        pintor.setFont(negrita)
        pintor.drawText(QRectF(0, 8, ancho, 22), Qt.AlignmentFlag.AlignCenter, titulo)

        total = sum(datos.values())
        area = QRectF(60, 40, 180, 180)
        angulo = 90 * 16  # Qt mide los ángulos en 1/16 de grado
        for i, (etiqueta, valor) in enumerate(datos.items()):
            tramo = round(-360 * 16 * valor / total)
            pintor.setBrush(QColor(self.PALETA[i % len(self.PALETA)]))
            pintor.setPen(QColor("#ffffff"))
            pintor.drawPie(area, angulo, tramo)
            angulo += tramo

        pintor.setFont(QFont("Segoe UI", 9))
        y = 235
        for i, (etiqueta, valor) in enumerate(datos.items()):
            pintor.setBrush(QColor(self.PALETA[i % len(self.PALETA)]))
            pintor.setPen(Qt.PenStyle.NoPen)
            pintor.drawRect(20, y + 3, 11, 11)
            pintor.setPen(QColor("#333333"))
            pintor.drawText(QRectF(38, y, ancho - 45, 18), Qt.AlignmentFlag.AlignVCenter, f"{etiqueta}: {valor:g} ({valor * 100 / total:.0f} %)")
            y += 20
        pintor.end()
        self.lblGrafica.setPixmap(lienzo)

    def limpiar_grafica(self):
        self.lblGrafica.clear()
