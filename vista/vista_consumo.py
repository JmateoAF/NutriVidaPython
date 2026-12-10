from PyQt6.QtCore import QDate

from modelo.detalle_consumo import DetalleConsumo
from src.guis.frm_consumo import Ui_frmConsumo
from vista.vista_base import VistaBase

class VistaConsumo(VistaBase, Ui_frmConsumo):
    COLORES = {"ok": "#2e7d32", "alerta": "#c62828", "info": "#1565c0"}

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbTipoComida.addItems(DetalleConsumo.TIPOS_COMIDA)
        self.dtFecha.setDate(QDate.currentDate())
        self.dtFecha.setMaximumDate(QDate.currentDate())  # El consumo se registra hasta el día de hoy
        self.configurar_tabla(self.tblDetalle, ["Tipo de comida", "Alimento", "Cantidad", "Porciones", "Calorías"])

    def cargar_personas(self, personas):
        self.cargar_combo(self.cmbPersona, [(f"{p.cedula} - {p.nombre}", p.cedula) for p in personas])

    def cargar_alimentos(self, alimentos):
        self.cargar_combo(self.cmbAlimento, [(a.etiqueta(), a.codigo) for a in alimentos])

    def cedula_actual(self):
        return self.cmbPersona.currentData()

    def fecha_actual(self):
        return self.dtFecha.date().toPyDate()

    def capturar_detalle(self):
        return {
            "tipo_comida": self.cmbTipoComida.currentText() if self.cmbTipoComida.currentIndex() > 0 else "",
            "codigo_alimento": self.cmbAlimento.currentData(),
            "porciones": self.spnPorciones.value(),
        }

    def cargar_detalles(self, detalles):
        filas = [(d.tipo_comida, d.alimento_consumido.nombre, d.alimento_consumido.obtener_cantidad(),
                  d.cantidad_porciones, d.calcular_subtotal_calorias()) for d in detalles]
        self.llenar_tabla(self.tblDetalle, filas)
        self.btnQuitar.setEnabled(False)

    def indice_detalle_seleccionado(self):
        filas = self.tblDetalle.selectionModel().selectedRows()
        return filas[0].row() if filas else None

    def mostrar_totales(self, total, meta_texto, estado_texto, tipo_estado="info"):
        self.lblTotalDia.setText(f"Total del día: {total:.2f} kcal")
        self.lblMetaDiaria.setText(meta_texto)
        self.lblEstadoMeta.setStyleSheet(f"color:{self.COLORES[tipo_estado]};")
        self.lblEstadoMeta.setText(estado_texto)
