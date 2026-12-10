from datetime import date

from controlador.controlador_base import ControladorBase
from modelo.errores import ErrorValidacion
from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona

class ControladorPersona(ControladorBase):
    def __init__(self, modelo, vista):
        super().__init__(modelo, vista)

        self.vista.btnGuardar.clicked.connect(self.guardar)
        self.vista.btnModificar.clicked.connect(self.modificar)
        self.vista.btnEliminar.clicked.connect(self.eliminar)
        self.vista.btnLimpiar.clicked.connect(self.limpiar)
        self.vista.btnBuscar.clicked.connect(self.buscar)
        self.vista.txtBuscar.returnPressed.connect(self.buscar)
        self.vista.tblPersonas.itemSelectionChanged.connect(self.cargar_seleccion)

        self.vista.cmbPersonaSeguimiento.currentIndexChanged.connect(self.mostrar_seguimiento)
        self.vista.dspnPesoRegistrado.valueChanged.connect(self.actualizar_imc)
        self.vista.btnGuardarSeguimiento.clicked.connect(self.guardar_seguimiento)
        self.vista.btnLimpiarSeguimiento.clicked.connect(self.limpiar_seguimiento)

        self.refrescar()
        self.mostrar_seguimiento()

    # ---------------------------------------------------------------- validaciones
    @staticmethod
    def _validar_base(datos):
        cedula = datos["cedula"]
        if not cedula:
            raise ErrorValidacion("Debe ingresar la cédula.", "txtCedula")
        if not Persona.validar_cedula(cedula):
            raise ErrorValidacion("La cédula ingresada no es válida.", "txtCedula")
        nombre = " ".join(datos["nombre"].split())
        if not nombre:
            raise ErrorValidacion("Debe ingresar el nombre.", "txtNombre")
        for caracter in nombre:
            if not (caracter.isalpha() or caracter == " "):
                raise ErrorValidacion("El nombre solo debe contener letras.", "txtNombre")
        if not datos["sexo"]:
            raise ErrorValidacion("Debe seleccionar el sexo.", "cmbSexo")
        return cedula, nombre

    @staticmethod
    def _construir_objetivo(datos):
        if not datos["tipo"]:
            raise ErrorValidacion("Debe seleccionar el tipo de objetivo.", "cmbTipoObjetivo")
        if datos["meta_calorica"] <= 0:
            raise ErrorValidacion("La meta calórica debe ser mayor que cero.", "dspnMetaCalorica")
        if datos["peso_deseado"] <= 0:
            raise ErrorValidacion("El peso deseado debe ser mayor que cero.", "dspnPesoDeseado")
        return ObjetivoNutricional(datos["tipo"], datos["meta_calorica"], datos["peso_deseado"], datos["fecha_inicio"])

    # ---------------------------------------------------------------- operaciones del diagrama
    def registrar_persona(self, datos):
        try:
            cedula, nombre = self._validar_base(datos)
            persona = Persona(cedula, nombre, datos["edad"], datos["estatura"], datos["sexo"])
            if not self.modelo.agregar_persona(persona):
                raise ErrorValidacion("Ya existe una persona con esa cédula.", "txtCedula")
        except ErrorValidacion as error:
            return self.vista.advertir(str(error), error.campo)
        return self.guardar_datos()

    def modificar_persona(self, cedula, datos):
        try:
            datos_con_cedula = dict(datos)
            datos_con_cedula["cedula"] = cedula
            _, nombre = self._validar_base(datos_con_cedula)
        except ErrorValidacion as error:
            return self.vista.advertir(str(error), error.campo)
        if not self.modelo.modificar_persona(cedula, nombre, datos["edad"], datos["estatura"], datos["sexo"]):
            return self.vista.advertir("No existe una persona con esa cédula.")
        return self.guardar_datos()

    def eliminar_persona(self, cedula):
        if not self.modelo.eliminar_persona(cedula):
            return self.vista.advertir("No existe una persona con esa cédula.")
        return self.guardar_datos()

    def agregar_objetivo(self, cedula, datos):
        persona = self.modelo.buscar_persona(cedula)
        if persona is None:
            return self.vista.advertir("No existe una persona con esa cédula.")
        try:
            persona.establecer_objetivo(self._construir_objetivo(datos))
        except ErrorValidacion as error:
            return self.vista.advertir(str(error), error.campo)
        return self.guardar_datos()

    def agregar_seguimiento(self, cedula, datos):
        persona = self.modelo.buscar_persona(cedula) if cedula else None
        if persona is None:
            return self.vista.advertir("Debe seleccionar una persona.", "cmbPersonaSeguimiento")
        if datos["fecha"] > date.today():
            return self.vista.advertir("La fecha de registro no puede ser futura.", "dtFechaRegistro")
        if persona.buscar_evaluacion(datos["fecha"]) is not None:
            return self.vista.advertir("Ya existe una evaluación registrada en esa fecha.", "dtFechaRegistro")
        persona.agregar_evaluacion(datos["fecha"], datos["peso"], datos["observaciones"])
        return self.guardar_datos()

    # ---------------------------------------------------------------- eventos de la pestaña "Datos base y objetivo"
    def guardar(self):
        datos = self.vista.capturar_datos_base()
        objetivo = self.vista.capturar_objetivo()
        try:  # Se valida todo antes de guardar para no dejar una persona sin objetivo
            self._validar_base(datos)
            self._construir_objetivo(objetivo)
        except ErrorValidacion as error:
            self.vista.advertir(str(error), error.campo)
            return
        if self.registrar_persona(datos) and self.agregar_objetivo(datos["cedula"], objetivo):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
            self.refrescar()

    def modificar(self):
        cedula = self.vista.cedula_seleccionada()
        if cedula is None:
            self.vista.advertir("Debe seleccionar una persona de la tabla.")
            return
        datos = self.vista.capturar_datos_base()
        objetivo = self.vista.capturar_objetivo()
        try:
            datos_con_cedula = dict(datos)
            datos_con_cedula["cedula"] = cedula
            self._validar_base(datos_con_cedula)
            self._construir_objetivo(objetivo)
        except ErrorValidacion as error:
            self.vista.advertir(str(error), error.campo)
            return
        if self.modificar_persona(cedula, datos) and self.agregar_objetivo(cedula, objetivo):
            self.vista.informar("Registro exitoso", "La información fue guardada correctamente.")
            self.limpiar()
            self.refrescar()

    def eliminar(self):
        cedula = self.vista.cedula_seleccionada()
        persona = self.modelo.buscar_persona(cedula) if cedula else None
        if persona is None:
            self.vista.advertir("Debe seleccionar una persona de la tabla.")
            return
        if not self.vista.preguntar("Confirmar eliminación",
                                    f"¿Desea eliminar a {persona.nombre}? Se borrará también su seguimiento y su consumo."):
            return
        if self.eliminar_persona(cedula):
            self.vista.informar("Registro eliminado", "La persona fue eliminada correctamente.")
            self.limpiar()
            self.refrescar()

    def limpiar(self):
        self.vista.limpiar_datos_base()
        self.cargar_tabla()

    def buscar(self):
        self.cargar_tabla()

    def cargar_tabla(self):
        texto = self.vista.txtBuscar.text().strip().lower()
        coincidencias = filter(lambda persona: texto in persona.cedula or texto in persona.nombre.lower(),
                               self.modelo.listar_personas())
        self.vista.cargar_tabla(list(coincidencias))

    def cargar_seleccion(self):
        cedula = self.vista.cedula_seleccionada()
        persona = self.modelo.buscar_persona(cedula) if cedula else None
        if persona is None:
            return
        self.vista.mostrar_persona(persona)
        self.vista.modo_edicion(True)

    def refrescar(self):
        self.cargar_tabla()
        self.vista.cargar_personas(self.modelo.listar_personas(), self.vista.cedula_seguimiento())

    # ---------------------------------------------------------------- eventos de la pestaña "Seguimiento"
    def guardar_seguimiento(self):
        cedula = self.vista.cedula_seguimiento()
        if self.agregar_seguimiento(cedula, self.vista.capturar_seguimiento()):
            self.vista.informar("Registro exitoso", "La evaluación fue guardada correctamente.")
            self.vista.limpiar_seguimiento()
            self.cargar_tabla()
            self.mostrar_seguimiento()

    def limpiar_seguimiento(self):
        self.vista.limpiar_seguimiento()

    def actualizar_imc(self):
        persona = self.modelo.buscar_persona(self.vista.cedula_seguimiento() or "")
        if persona is None:
            self.vista.mostrar_imc("")
            return
        imc = persona.calcular_imc_actual(self.vista.dspnPesoRegistrado.value())
        self.vista.mostrar_imc(f"{imc:.2f} - {Persona.clasificar_imc(imc)}")

    def mostrar_seguimiento(self):
        """Carga el historial y el estado del objetivo de la persona elegida en la pestaña de seguimiento."""
        persona = self.modelo.buscar_persona(self.vista.cedula_seguimiento() or "")
        self.actualizar_imc()
        if persona is None:
            self.vista.cargar_historial([])
            self.vista.mostrar_estado_objetivo("Seleccione una persona para ver el estado de su objetivo.")
            return
        self.vista.cargar_historial(sorted(persona.evaluaciones, key=lambda e: e.fecha_registro, reverse=True))
        objetivo, peso = persona.objetivo, persona.obtener_ultimo_peso()
        if objetivo is None:
            self.vista.mostrar_estado_objetivo("La persona no tiene un objetivo definido.")
        elif peso is None:
            self.vista.mostrar_estado_objetivo(f"Objetivo: {objetivo.tipo_objetivo} (peso deseado {objetivo.peso_deseado:g} kg). Aún no hay evaluaciones.")
        elif objetivo.esta_cumplido(peso):
            self.vista.mostrar_estado_objetivo(f"Objetivo cumplido: peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.", "#2e7d32")
        else:
            self.vista.mostrar_estado_objetivo(f"Objetivo en progreso ({objetivo.tipo_objetivo}): peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg.", "#1565c0")
