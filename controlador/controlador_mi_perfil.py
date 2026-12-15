from datetime import date

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QHeaderView, QTableWidgetItem

from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona

class ControladorMiPerfil:
    def __init__(self, modelo, vista, persona):
        self.modelo = modelo
        self.vista = vista
        self.persona = persona

        self.vista.cmbSexo.addItems(Persona.SEXOS)
        self.vista.cmbTipoObjetivo.addItems(ObjetivoNutricional.TIPOS)

        self.vista.tblSeguimientos.setColumnCount(5)
        self.vista.tblSeguimientos.setHorizontalHeaderLabels(["Fecha", "Peso (kg)", "IMC", "Clasificación", "Observaciones"])
        self.vista.tblSeguimientos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.vista.btnGuardar.clicked.connect(self.guardar_perfil)
        self.vista.dspnPesoRegistrado.valueChanged.connect(self.actualizar_imc)
        self.vista.btnGuardarSeguimiento.clicked.connect(self.guardar_seguimiento)
        self.vista.btnLimpiarSeguimiento.clicked.connect(self.limpiar_seguimiento)
        self.vista.btnSalir.clicked.connect(self.vista.close)

        self.mostrar_persona()
        self.mostrar_seguimiento()

    def mostrar_mi_perfil(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()

    def mostrar_persona(self):
        self.vista.txtCedula.setText(self.persona.cedula)
        self.vista.txtNombre.setText(self.persona.nombre)
        self.vista.spnEdad.setValue(self.persona.edad)
        self.vista.dspnEstatura.setValue(self.persona.estatura)
        self.vista.cmbSexo.setCurrentText(self.persona.sexo)

        objetivo = self.persona.objetivo

        if objetivo is None:
            self.vista.cmbTipoObjetivo.setCurrentIndex(0)
            return

        self.vista.cmbTipoObjetivo.setCurrentText(objetivo.tipo_objetivo)
        self.vista.dspnMetaCalorica.setValue(objetivo.meta_calorica_diaria)
        self.vista.dspnPesoDeseado.setValue(objetivo.peso_deseado)
        self.vista.dtFechaInicio.setDate(QDate(objetivo.fecha_inicio.year, objetivo.fecha_inicio.month, objetivo.fecha_inicio.day))

    def guardar_perfil(self):
        if not self.vista.campos_completos(): return None

        nombre = " ".join(self.vista.txtNombre.text().split())

        if not Persona.validar_nombre(nombre): return self.vista.advertir("El nombre solo debe contener letras.", self.vista.txtNombre)
        if self.vista.dspnMetaCalorica.value() <= 0: return self.vista.advertir("La meta calórica debe ser mayor que cero.", self.vista.dspnMetaCalorica)
        if self.vista.dspnPesoDeseado.value() <= 0: return self.vista.advertir("El peso deseado debe ser mayor que cero.", self.vista.dspnPesoDeseado)

        objetivo = ObjetivoNutricional(self.vista.cmbTipoObjetivo.currentText(), self.vista.dspnMetaCalorica.value(), self.vista.dspnPesoDeseado.value(), self.vista.dtFechaInicio.date().toPyDate())

        if (self.modelo.modificar_persona(self.persona.cedula, nombre, self.vista.spnEdad.value(), self.vista.dspnEstatura.value(), self.vista.cmbSexo.currentText())
                and self.modelo.establecer_objetivo(self.persona.cedula, objetivo)):
            self.vista.informar("Registro exitoso", "Sus datos y objetivo fueron actualizados.")
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def guardar_seguimiento(self):
        fecha = self.vista.dtFechaRegistro.date().toPyDate()

        if fecha > date.today(): return self.vista.advertir("La fecha de registro no puede ser futura.", self.vista.dtFechaRegistro)
        if self.persona.buscar_evaluacion(fecha) is not None: return self.vista.advertir("Ya existe una evaluación registrada en esa fecha.", self.vista.dtFechaRegistro)

        if self.modelo.agregar_evaluacion(self.persona.cedula, fecha, self.vista.dspnPesoRegistrado.value(), self.vista.txaObservaciones.toPlainText().strip()):
            self.vista.informar("Registro exitoso", "La evaluación fue guardada correctamente.")
            self.limpiar_seguimiento()
            self.mostrar_seguimiento()
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def limpiar_seguimiento(self):
        self.vista.dtFechaRegistro.setDate(QDate.currentDate())
        self.vista.txaObservaciones.clear()

    def actualizar_imc(self):
        imc = self.persona.calcular_imc_actual(self.vista.dspnPesoRegistrado.value())

        self.vista.txtImcCalculado.setText(f"{imc:.2f} - {Persona.clasificar_imc(imc)}")

    def mostrar_seguimiento(self):
        self.actualizar_imc()

        evaluaciones = sorted(self.persona.evaluaciones, key=lambda evaluacion: evaluacion.fecha_registro, reverse=True)

        self.vista.tblSeguimientos.setRowCount(len(evaluaciones))

        for fila, evaluacion in enumerate(evaluaciones):
            datos = [evaluacion.fecha_registro.strftime("%d/%m/%Y"), f"{evaluacion.peso_registrado:.2f}", evaluacion.imc_calculado, Persona.clasificar_imc(evaluacion.imc_calculado), evaluacion.observaciones]

            for columna, informacion in enumerate(datos):
                self.vista.tblSeguimientos.setItem(fila, columna, QTableWidgetItem(str(informacion)))

        objetivo = self.persona.objetivo
        peso = self.persona.obtener_ultimo_peso()

        if objetivo is None: self.vista.lblEstadoObjetivo.setText("Aún no tiene un objetivo nutricional definido.")
        elif peso is None: self.vista.lblEstadoObjetivo.setText(f"Objetivo: {objetivo.tipo_objetivo} (peso deseado {objetivo.peso_deseado:g} kg). Aún no hay evaluaciones.")
        elif objetivo.esta_cumplido(peso): self.vista.lblEstadoObjetivo.setText(f"Objetivo cumplido: peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.")
        else: self.vista.lblEstadoObjetivo.setText(f"Objetivo en progreso ({objetivo.tipo_objetivo}): peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.")
