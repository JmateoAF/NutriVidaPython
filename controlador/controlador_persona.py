from datetime import date

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QHeaderView, QTableWidgetItem

from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona

class ControladorPersona:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista

        self.vista.cmbSexo.addItems(Persona.SEXOS)
        self.vista.cmbTipoObjetivo.addItems(ObjetivoNutricional.TIPOS)

        self.vista.tblPersonas.setColumnCount(9)
        self.vista.tblPersonas.setHorizontalHeaderLabels(["Cédula", "Nombre", "Edad", "Estatura", "Sexo", "Objetivo", "Peso actual", "IMC", "Clasificación"])
        self.vista.tblPersonas.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.vista.tblPersonas.horizontalHeader().setStretchLastSection(True)

        self.vista.tblSeguimientos.setColumnCount(5)
        self.vista.tblSeguimientos.setHorizontalHeaderLabels(["Fecha", "Peso (kg)", "IMC", "Clasificación", "Observaciones"])
        self.vista.tblSeguimientos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.vista.tblSeguimientos.horizontalHeader().setStretchLastSection(True)

        self.vista.btnGuardar.clicked.connect(self.guardar)
        self.vista.btnModificar.clicked.connect(self.modificar)
        self.vista.btnEliminar.clicked.connect(self.eliminar)
        self.vista.btnLimpiar.clicked.connect(self.limpiar)
        self.vista.btnBuscar.clicked.connect(self.cargar_tabla)
        self.vista.txtBuscar.returnPressed.connect(self.cargar_tabla)
        self.vista.tblPersonas.itemSelectionChanged.connect(self.cargar_seleccion)

        self.vista.cmbPersonaSeguimiento.currentIndexChanged.connect(self.mostrar_seguimiento)
        self.vista.dspnPesoRegistrado.valueChanged.connect(self.actualizar_imc)
        self.vista.btnGuardarSeguimiento.clicked.connect(self.guardar_seguimiento)
        self.vista.btnLimpiarSeguimiento.clicked.connect(self.limpiar_seguimiento)
        self.vista.btnSalir.clicked.connect(self.vista.close)

        self.modo_edicion(False)
        self.cargar_tabla()
        self.cargar_personas()
        self.mostrar_seguimiento()

    def mostrar_persona(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()

    def obtener_nombre(self):
        return " ".join(self.vista.txtNombre.text().split())

    def crear_objetivo(self):
        return ObjetivoNutricional(self.vista.cmbTipoObjetivo.currentText(), self.vista.dspnMetaCalorica.value(), self.vista.dspnPesoDeseado.value(), self.vista.dtFechaInicio.date().toPyDate())

    def datos_validos(self):
        if not Persona.validar_nombre(self.obtener_nombre()): return self.vista.advertir("El nombre solo debe contener letras.", self.vista.txtNombre)
        if self.vista.dspnMetaCalorica.value() <= 0: return self.vista.advertir("La meta calórica debe ser mayor que cero.", self.vista.dspnMetaCalorica)
        if self.vista.dspnPesoDeseado.value() <= 0: return self.vista.advertir("El peso deseado debe ser mayor que cero.", self.vista.dspnPesoDeseado)

        return True

    def guardar(self):
        if not self.vista.campos_completos(): return None

        cedula = self.vista.txtCedula.text().strip()

        if not Persona.validar_cedula(cedula): return self.vista.advertir("La cédula ingresada no es válida.", self.vista.txtCedula)
        if self.modelo.buscar_persona(cedula): return self.vista.advertir("Ya existe una persona con esa cédula.", self.vista.txtCedula)
        if not self.datos_validos(): return None

        persona = Persona(cedula, self.obtener_nombre(), self.vista.spnEdad.value(), self.vista.dspnEstatura.value(), self.vista.cmbSexo.currentText())

        if self.modelo.agregar_persona(persona) and self.modelo.establecer_objetivo(cedula, self.crear_objetivo()):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
            self.cargar_personas()
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def modificar(self):
        cedula = self.cedula_seleccionada()

        if cedula is None: return self.vista.advertir("Debe seleccionar una persona de la tabla.", self.vista.tblPersonas)
        if not self.vista.campos_completos(): return None
        if not self.datos_validos(): return None

        if (self.modelo.modificar_persona(cedula, self.obtener_nombre(), self.vista.spnEdad.value(), self.vista.dspnEstatura.value(), self.vista.cmbSexo.currentText())
                and self.modelo.establecer_objetivo(cedula, self.crear_objetivo())):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
            self.cargar_personas()
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def eliminar(self):
        cedula = self.cedula_seleccionada()
        persona = self.modelo.buscar_persona(cedula) if cedula else None

        if persona is None: return self.vista.advertir("Debe seleccionar una persona de la tabla.", self.vista.tblPersonas)
        if not self.vista.preguntar("Confirmar eliminación", f"¿Desea eliminar a {persona.nombre}? Se borrará también su seguimiento y su consumo."): return None

        if self.modelo.eliminar_persona(cedula):
            self.vista.informar("Registro eliminado", "La persona fue eliminada correctamente.")
            self.limpiar()
            self.cargar_personas()
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible eliminar la información.")

        return None

    def limpiar(self):
        self.vista.txtCedula.clear()
        self.vista.txtNombre.clear()
        self.vista.spnEdad.setValue(25)
        self.vista.dspnEstatura.setValue(1.70)
        self.vista.cmbSexo.setCurrentIndex(0)
        self.vista.cmbTipoObjetivo.setCurrentIndex(0)
        self.vista.dspnMetaCalorica.setValue(2000)
        self.vista.dspnPesoDeseado.setValue(70)
        self.vista.dtFechaInicio.setDate(QDate.currentDate())
        self.vista.txtBuscar.clear()
        self.vista.tblPersonas.clearSelection()

        self.modo_edicion(False)
        self.cargar_tabla()
        self.vista.txtCedula.setFocus()

    def modo_edicion(self, editando):
        self.vista.txtCedula.setReadOnly(editando)
        self.vista.btnGuardar.setEnabled(not editando)
        self.vista.btnModificar.setEnabled(editando)
        self.vista.btnEliminar.setEnabled(editando)

    def cedula_seleccionada(self):
        filas = self.vista.tblPersonas.selectionModel().selectedRows()

        return self.vista.tblPersonas.item(filas[0].row(), 0).text() if filas else None

    def cargar_tabla(self):
        texto = self.vista.txtBuscar.text().strip().lower()
        personas = list(filter(lambda persona: texto in persona.cedula or texto in persona.nombre.lower(), self.modelo.listar_personas()))

        self.vista.tblPersonas.setRowCount(len(personas))

        for fila, persona in enumerate(personas):
            peso = persona.obtener_ultimo_peso()
            imc = persona.obtener_imc_actual()
            datos = [persona.cedula, persona.nombre, persona.edad, f"{persona.estatura:.2f} m", persona.sexo,
                     persona.objetivo.tipo_objetivo if persona.objetivo else "-",
                     f"{peso:.1f} kg" if peso is not None else "-", imc if imc is not None else "-", persona.obtener_categoria_imc()]

            for columna, informacion in enumerate(datos):
                self.vista.tblPersonas.setItem(fila, columna, QTableWidgetItem(str(informacion)))

    def cargar_seleccion(self):
        cedula = self.cedula_seleccionada()
        persona = self.modelo.buscar_persona(cedula) if cedula else None

        if persona is None: return

        self.vista.txtCedula.setText(persona.cedula)
        self.vista.txtNombre.setText(persona.nombre)
        self.vista.spnEdad.setValue(persona.edad)
        self.vista.dspnEstatura.setValue(persona.estatura)
        self.vista.cmbSexo.setCurrentText(persona.sexo)

        objetivo = persona.objetivo

        if objetivo is not None:
            self.vista.cmbTipoObjetivo.setCurrentText(objetivo.tipo_objetivo)
            self.vista.dspnMetaCalorica.setValue(objetivo.meta_calorica_diaria)
            self.vista.dspnPesoDeseado.setValue(objetivo.peso_deseado)
            self.vista.dtFechaInicio.setDate(QDate(objetivo.fecha_inicio.year, objetivo.fecha_inicio.month, objetivo.fecha_inicio.day))
        else:
            self.vista.cmbTipoObjetivo.setCurrentIndex(0)
            self.vista.dspnMetaCalorica.setValue(2000)
            self.vista.dspnPesoDeseado.setValue(70)
            self.vista.dtFechaInicio.setDate(QDate.currentDate())

        self.modo_edicion(True)

    def cargar_personas(self):
        cedula_actual = self.vista.cmbPersonaSeguimiento.currentData()

        self.vista.cmbPersonaSeguimiento.blockSignals(True)
        self.vista.cmbPersonaSeguimiento.clear()
        self.vista.cmbPersonaSeguimiento.addItem("Seleccione...")

        for persona in self.modelo.listar_personas():
            self.vista.cmbPersonaSeguimiento.addItem(f"{persona.cedula} - {persona.nombre}", persona.cedula)

        self.vista.cmbPersonaSeguimiento.setCurrentIndex(max(self.vista.cmbPersonaSeguimiento.findData(cedula_actual), 0))
        self.vista.cmbPersonaSeguimiento.blockSignals(False)

    def guardar_seguimiento(self):
        if not self.vista.seguimiento_completo(): return None

        cedula = self.vista.cmbPersonaSeguimiento.currentData()
        persona = self.modelo.buscar_persona(cedula)
        fecha = self.vista.dtFechaRegistro.date().toPyDate()

        if fecha > date.today(): return self.vista.advertir("La fecha de registro no puede ser futura.", self.vista.dtFechaRegistro)
        if persona.buscar_evaluacion(fecha) is not None: return self.vista.advertir("Ya existe una evaluación registrada en esa fecha.", self.vista.dtFechaRegistro)

        if self.modelo.agregar_evaluacion(cedula, fecha, self.vista.dspnPesoRegistrado.value(), self.vista.txaObservaciones.toPlainText().strip()):
            self.vista.informar("Registro exitoso", "La evaluación fue guardada correctamente.")
            self.limpiar_seguimiento()
            self.cargar_tabla()
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def limpiar_seguimiento(self):
        self.vista.dtFechaRegistro.setDate(QDate.currentDate())
        self.vista.txaObservaciones.clear()

    def actualizar_imc(self):
        persona = self.modelo.buscar_persona(self.vista.cmbPersonaSeguimiento.currentData() or "")

        if persona is None:
            self.vista.txtImcCalculado.setText("")
            return

        imc = persona.calcular_imc_actual(self.vista.dspnPesoRegistrado.value())
        self.vista.txtImcCalculado.setText(f"{imc:.2f} - {Persona.clasificar_imc(imc)}")

    def mostrar_seguimiento(self):
        persona = self.modelo.buscar_persona(self.vista.cmbPersonaSeguimiento.currentData() or "")

        self.actualizar_imc()

        if persona is None:
            self.vista.tblSeguimientos.setRowCount(0)
            self.vista.lblEstadoObjetivo.setText("Seleccione una persona para ver el estado de su objetivo.")
            return

        evaluaciones = sorted(persona.evaluaciones, key=lambda evaluacion: evaluacion.fecha_registro, reverse=True)

        self.vista.tblSeguimientos.setRowCount(len(evaluaciones))

        for fila, evaluacion in enumerate(evaluaciones):
            datos = [evaluacion.fecha_registro.strftime("%d/%m/%Y"), f"{evaluacion.peso_registrado:.2f}", evaluacion.imc_calculado, Persona.clasificar_imc(evaluacion.imc_calculado), evaluacion.observaciones]

            for columna, informacion in enumerate(datos):
                self.vista.tblSeguimientos.setItem(fila, columna, QTableWidgetItem(str(informacion)))

        objetivo = persona.objetivo
        peso = persona.obtener_ultimo_peso()

        if objetivo is None: self.vista.lblEstadoObjetivo.setText("La persona no tiene un objetivo definido.")
        elif peso is None: self.vista.lblEstadoObjetivo.setText(f"Objetivo: {objetivo.tipo_objetivo} (peso deseado {objetivo.peso_deseado:g} kg). Aún no hay evaluaciones.")
        elif objetivo.esta_cumplido(peso): self.vista.lblEstadoObjetivo.setText(f"Objetivo cumplido: peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.")
        else: self.vista.lblEstadoObjetivo.setText(f"Objetivo en progreso ({objetivo.tipo_objetivo}): peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.")