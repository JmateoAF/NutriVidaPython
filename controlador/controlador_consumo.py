from datetime import date

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHeaderView, QTableWidgetItem

from modelo.detalle_consumo import DetalleConsumo

class ControladorConsumo:
    def __init__(self, modelo, vista, persona_actual=None):
        self.modelo = modelo
        self.vista = vista
        self.persona_actual = persona_actual

        self.vista.cmbTipoComida.addItems(DetalleConsumo.TIPOS_COMIDA)

        self.vista.tblDetalle.setColumnCount(5)
        self.vista.tblDetalle.setHorizontalHeaderLabels(["Tipo de comida", "Alimento", "Cantidad", "Porciones", "Calorías"])
        self.vista.tblDetalle.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        if self.persona_actual is not None:
            self.vista.cmbPersona.clear()
            self.vista.cmbPersona.addItem(f"{self.persona_actual.cedula} - {self.persona_actual.nombre}", self.persona_actual.cedula)
        else:
            for persona in self.modelo.listar_personas():
                self.vista.cmbPersona.addItem(f"{persona.cedula} - {persona.nombre}", persona.cedula)

        for alimento in self.modelo.listar_alimentos():
            self.vista.cmbAlimento.addItem(alimento.etiqueta(), alimento.codigo)

        self.vista.btnAgregar.clicked.connect(self.agregar)
        self.vista.btnQuitar.clicked.connect(self.quitar)
        self.vista.btnSalir.clicked.connect(self.vista.close)
        self.vista.cmbPersona.currentIndexChanged.connect(self.cargar_registro)
        self.vista.dtFecha.dateChanged.connect(self.cargar_registro)
        self.vista.tblDetalle.itemSelectionChanged.connect(self.habilitar_quitar)

        self.cargar_registro()

    def mostrar_consumo(self):
        if self.persona_actual is not None and not self.modelo.catalogo_alimentos:
            self.vista.informar("Datos insuficientes", "Aún no existen alimentos registrados en el catálogo.")
            return

        if self.persona_actual is None and (not self.modelo.personas or not self.modelo.catalogo_alimentos):
            self.vista.informar("Datos insuficientes", "Primero debe registrar al menos una persona y un alimento.")
            return

        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()

    def agregar(self):
        if not self.vista.campos_completos(): return None

        cedula = self.vista.cmbPersona.currentData()
        fecha = self.vista.dtFecha.date().toPyDate()
        porciones = self.vista.spnPorciones.value()

        if fecha > date.today(): return self.vista.advertir("La fecha no puede ser futura.", self.vista.dtFecha)
        if porciones <= 0: return self.vista.advertir("Las porciones deben ser mayores que cero.", self.vista.spnPorciones)

        alimento = self.modelo.buscar_alimento(self.vista.cmbAlimento.currentData())
        detalle = DetalleConsumo(self.vista.cmbTipoComida.currentText(), porciones, alimento)

        if self.modelo.agregar_detalle_consumo(cedula, fecha, detalle): self.cargar_registro()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def quitar(self):
        indice = self.indice_seleccionado()

        if indice is None: return self.vista.advertir("Debe seleccionar un detalle de la tabla.", self.vista.tblDetalle)

        if self.modelo.quitar_detalle_consumo(self.vista.cmbPersona.currentData(), self.vista.dtFecha.date().toPyDate(), indice): self.cargar_registro()
        else: self.vista.critico("Error", "No fue posible eliminar la información.")

        return None

    def habilitar_quitar(self):
        self.vista.btnQuitar.setEnabled(self.indice_seleccionado() is not None)

    def indice_seleccionado(self):
        filas = self.vista.tblDetalle.selectionModel().selectedRows()

        return filas[0].row() if filas else None

    def cargar_registro(self):
        persona = self.modelo.buscar_persona(self.vista.cmbPersona.currentData() or "")
        registro = persona.buscar_registro(self.vista.dtFecha.date().toPyDate()) if persona else None
        detalles = registro.detalles if registro else []
        total = registro.calcular_total_dia() if registro else 0.0

        self.vista.tblDetalle.setRowCount(len(detalles))

        for fila, detalle in enumerate(detalles):
            datos = [detalle.tipo_comida, detalle.alimento_consumido.nombre, detalle.alimento_consumido.obtener_cantidad(), detalle.cantidad_porciones, detalle.calcular_subtotal_calorias()]

            for columna, informacion in enumerate(datos):
                self.vista.tblDetalle.setItem(fila, columna, QTableWidgetItem(str(informacion)))

        self.vista.btnQuitar.setEnabled(False)
        self.vista.lblTotalDia.setText(f"Total del día: {total:.2f} kcal")

        objetivo = persona.objetivo if persona else None

        if persona is None:
            self.vista.lblMetaDiaria.setText("Meta diaria: -")
            self.vista.lblEstadoMeta.setText("")
            return

        if objetivo is None:
            self.vista.lblMetaDiaria.setText("Meta diaria: sin objetivo definido")
            self.vista.lblEstadoMeta.setText("")
            return

        diferencia = round(total - objetivo.meta_calorica_diaria, 2)

        self.vista.lblMetaDiaria.setText(f"Meta diaria: {objetivo.meta_calorica_diaria:g} kcal ({objetivo.tipo_objetivo})")

        if not detalles: self.vista.lblEstadoMeta.setText("Sin consumo registrado")
        elif objetivo.calorias_en_meta(total): self.vista.lblEstadoMeta.setText("Dentro de la meta")
        elif diferencia > 0: self.vista.lblEstadoMeta.setText(f"Excede la meta en {diferencia:g} kcal")
        else: self.vista.lblEstadoMeta.setText(f"Faltan {-diferencia:g} kcal para la meta")
