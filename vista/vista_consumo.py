from PyQt6.QtCore import QDate

from modelo.detalle_consumo import DetalleConsumo
from src.guis.frm_consumo import Ui_frmConsumo
from vista.vista_base import VistaBase

class VistaConsumo(VistaBase, Ui_frmConsumo):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbTipoComida.addItems(DetalleConsumo.TIPOS_COMIDA)
        self.dtFecha.setDate(QDate.currentDate())
        self.dtFecha.setMaximumDate(QDate.currentDate())  # El consumo se registra hasta el día de hoy
        self.configurar_tabla(self.tblDetalle, ["Tipo de comida", "Alimento", "Cantidad", "Porciones", "Calorías"])

    def cargar_personas(self, personas):
        elementos = []
        for p in personas:
            elementos.append((f"{p.cedula} - {p.nombre}", p.cedula))
        self.cargar_combo(self.cmbPersona, elementos)

    def fijar_persona(self, persona):
        self.cmbPersona.clear()
        self.cmbPersona.addItem(f"{persona.cedula} - {persona.nombre}", persona.cedula)
        self.cmbPersona.setCurrentIndex(0)

    def cargar_alimentos(self, alimentos):
        elementos = []
        for a in alimentos:
            elementos.append((a.etiqueta(), a.codigo))
        self.cargar_combo(self.cmbAlimento, elementos)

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
        filas = []
        for d in detalles:
            filas.append((
                d.tipo_comida,
                d.alimento_consumido.nombre,
                d.alimento_consumido.obtener_cantidad(),
                d.cantidad_porciones,
                d.calcular_subtotal_calorias(),
            ))
        self.llenar_tabla(self.tblDetalle, filas)
        self.btnQuitar.setEnabled(False)

    def indice_detalle_seleccionado(self):
        filas = self.tblDetalle.selectionModel().selectedRows()
        return filas[0].row() if filas else None

    def mostrar_totales(self, total, meta_texto, estado_texto):
        self.lblTotalDia.setText(f"Total del día: {total:.2f} kcal")
        self.lblMetaDiaria.setText(meta_texto)
        self.lblEstadoMeta.setText(estado_texto)
