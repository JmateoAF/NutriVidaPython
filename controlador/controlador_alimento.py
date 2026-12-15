from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHeaderView, QTableWidgetItem

from modelo.alimento import Alimento
from modelo.bebida import Bebida
from modelo.comida_solida import ComidaSolida

class ControladorAlimento:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista

        self.vista.cmbTipo.addItems(Alimento.TIPOS)

        self.vista.tblAlimentos.setColumnCount(8)
        self.vista.tblAlimentos.setHorizontalHeaderLabels(["Código", "Nombre", "Tipo", "Cantidad", "Calorías", "Proteínas", "Carbohidratos", "Grasas"])
        self.vista.tblAlimentos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.vista.tblAlimentos.horizontalHeader().setStretchLastSection(True)

        self.vista.btnGuardar.clicked.connect(self.guardar)
        self.vista.btnModificar.clicked.connect(self.modificar)
        self.vista.btnEliminar.clicked.connect(self.eliminar)
        self.vista.btnLimpiar.clicked.connect(self.limpiar)
        self.vista.btnBuscar.clicked.connect(self.cargar_tabla)
        self.vista.txtBuscar.returnPressed.connect(self.cargar_tabla)
        self.vista.tblAlimentos.itemSelectionChanged.connect(self.cargar_seleccion)
        self.vista.btnSalir.clicked.connect(self.vista.close)

        self.modo_edicion(False)
        self.cargar_tabla()

    def mostrar_alimento(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()

    def guardar(self):
        if not self.vista.campos_completos(): return None

        codigo = self.vista.txtCodigo.text().strip().upper()

        if not Alimento.validar_codigo(codigo): return self.vista.advertir("El código solo puede tener letras y números.", self.vista.txtCodigo)
        if self.vista.dspnCantidad.value() <= 0: return self.vista.advertir("La cantidad debe ser mayor que cero.", self.vista.dspnCantidad)
        if self.modelo.buscar_alimento(codigo): return self.vista.advertir("Ya existe un alimento con ese código.", self.vista.txtCodigo)

        nombre = self.vista.txtNombre.text().strip()
        calorias = self.vista.dspnCalorias.value()
        proteinas = self.vista.dspnProteinas.value()
        carbohidratos = self.vista.dspnCarbohidratos.value()
        grasas = self.vista.dspnGrasas.value()
        cantidad = self.vista.dspnCantidad.value()

        if self.vista.cmbTipo.currentText() == "Bebida": alimento = Bebida(codigo, nombre, calorias, proteinas, carbohidratos, grasas, cantidad, self.vista.chkEsAlcoholica.isChecked())
        else: alimento = ComidaSolida(codigo, nombre, calorias, proteinas, carbohidratos, grasas, cantidad)

        if self.modelo.agregar_alimento(alimento):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def modificar(self):
        codigo = self.codigo_seleccionado()

        if codigo is None: return self.vista.advertir("Debe seleccionar un alimento de la tabla.", self.vista.tblAlimentos)
        if not self.vista.campos_completos(): return None
        if self.vista.dspnCantidad.value() <= 0: return self.vista.advertir("La cantidad debe ser mayor que cero.", self.vista.dspnCantidad)

        if self.modelo.modificar_alimento(codigo, self.vista.txtNombre.text().strip(), self.vista.dspnCalorias.value(), self.vista.dspnProteinas.value(),
                                          self.vista.dspnCarbohidratos.value(), self.vista.dspnGrasas.value(), self.vista.dspnCantidad.value(), self.vista.chkEsAlcoholica.isChecked()):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def eliminar(self):
        codigo = self.codigo_seleccionado()
        alimento = self.modelo.buscar_alimento(codigo) if codigo else None

        if alimento is None: return self.vista.advertir("Debe seleccionar un alimento de la tabla.", self.vista.tblAlimentos)
        if self.modelo.alimento_en_uso(codigo): return self.vista.advertir("No se puede eliminar: el alimento ya fue usado en registros de consumo.", self.vista.tblAlimentos)
        if not self.vista.preguntar("Confirmar eliminación", f"¿Desea eliminar el alimento {alimento.nombre}?"): return None

        if self.modelo.eliminar_alimento(codigo):
            self.vista.informar("Registro eliminado", "El alimento fue eliminado correctamente.")
            self.limpiar()
        else: self.vista.critico("Error", "No fue posible eliminar la información.")

        return None

    def limpiar(self):
        self.vista.txtCodigo.clear()
        self.vista.txtNombre.clear()
        self.vista.cmbTipo.setCurrentIndex(0)
        self.vista.chkEsAlcoholica.setChecked(False)
        self.vista.dspnCalorias.setValue(0)
        self.vista.dspnProteinas.setValue(0)
        self.vista.dspnCarbohidratos.setValue(0)
        self.vista.dspnGrasas.setValue(0)
        self.vista.dspnCantidad.setValue(100)
        self.vista.txtBuscar.clear()
        self.vista.tblAlimentos.clearSelection()

        self.modo_edicion(False)
        self.cargar_tabla()
        self.vista.txtCodigo.setFocus()

    def modo_edicion(self, editando):
        self.vista.txtCodigo.setReadOnly(editando)
        self.vista.cmbTipo.setEnabled(not editando)
        self.vista.btnGuardar.setEnabled(not editando)
        self.vista.btnModificar.setEnabled(editando)
        self.vista.btnEliminar.setEnabled(editando)

    def codigo_seleccionado(self):
        filas = self.vista.tblAlimentos.selectionModel().selectedRows()

        return self.vista.tblAlimentos.item(filas[0].row(), 0).text() if filas else None

    def cargar_tabla(self):
        texto = self.vista.txtBuscar.text().strip().lower()
        alimentos = list(filter(lambda alimento: texto in alimento.codigo.lower() or texto in alimento.nombre.lower(), self.modelo.listar_alimentos()))

        self.vista.tblAlimentos.setRowCount(len(alimentos))

        for fila, alimento in enumerate(alimentos):
            tipo = alimento.obtener_tipo()

            if isinstance(alimento, Bebida) and alimento.es_alcoholica: tipo = tipo + " (alcohólica)"

            datos = [alimento.codigo, alimento.nombre, tipo, alimento.obtener_cantidad(), alimento.calorias, alimento.proteinas, alimento.carbohidratos, alimento.grasas]

            for columna, informacion in enumerate(datos):
                self.vista.tblAlimentos.setItem(fila, columna, QTableWidgetItem(str(informacion)))

    def cargar_seleccion(self):
        codigo = self.codigo_seleccionado()
        alimento = self.modelo.buscar_alimento(codigo) if codigo else None

        if alimento is None: return

        self.vista.txtCodigo.setText(alimento.codigo)
        self.vista.txtNombre.setText(alimento.nombre)
        self.vista.cmbTipo.setCurrentText(alimento.obtener_tipo())
        self.vista.dspnCantidad.setValue(alimento.obtener_valor_cantidad())
        self.vista.dspnCalorias.setValue(alimento.calorias)
        self.vista.dspnProteinas.setValue(alimento.proteinas)
        self.vista.dspnCarbohidratos.setValue(alimento.carbohidratos)
        self.vista.dspnGrasas.setValue(alimento.grasas)
        self.vista.chkEsAlcoholica.setChecked(isinstance(alimento, Bebida) and alimento.es_alcoholica)

        self.modo_edicion(True)