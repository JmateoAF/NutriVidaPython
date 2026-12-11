from datetime import date

from controlador.controlador_base import ControladorBase
from modelo.errores import ErrorValidacion
from modelo.objetivo_nutricional import ObjetivoNutricional
from modelo.persona import Persona


class ControladorMiPerfil(ControladorBase):
    def __init__(self, modelo, vista, persona):
        super().__init__(modelo, vista)
        self.persona = persona

        self.vista.btnGuardar.clicked.connect(self.guardar_datos_perfil)
        self.vista.dspnPesoRegistrado.valueChanged.connect(self.actualizar_imc)
        self.vista.btnGuardarSeguimiento.clicked.connect(self.guardar_seguimiento)
        self.vista.btnLimpiarSeguimiento.clicked.connect(self.vista.limpiar_seguimiento)

        self.vista.mostrar_persona(self.persona)
        self.mostrar_seguimiento()

    def guardar_datos_perfil(self):
        datos = self.vista.capturar_datos_base()
        objetivo = self.vista.capturar_objetivo()
        try:
            nombre = " ".join(datos["nombre"].split())
            if not nombre:
                raise ErrorValidacion("Debe ingresar el nombre.", "txtNombre")
            for caracter in nombre:
                if not (caracter.isalpha() or caracter == " "):
                    raise ErrorValidacion("El nombre solo debe contener letras.", "txtNombre")
            if not datos["sexo"]:
                raise ErrorValidacion("Debe seleccionar el sexo.", "cmbSexo")
            if not objetivo["tipo"]:
                raise ErrorValidacion("Debe seleccionar el tipo de objetivo.", "cmbTipoObjetivo")
            if objetivo["meta_calorica"] <= 0:
                raise ErrorValidacion("La meta calórica debe ser mayor que cero.", "dspnMetaCalorica")
            if objetivo["peso_deseado"] <= 0:
                raise ErrorValidacion("El peso deseado debe ser mayor que cero.", "dspnPesoDeseado")
        except ErrorValidacion as error:
            self.vista.advertir(str(error), error.campo)
            return

        self.modelo.modificar_persona(
            self.persona.cedula, nombre, datos["edad"], datos["estatura"], datos["sexo"]
        )
        self.persona.establecer_objetivo(
            ObjetivoNutricional(
                objetivo["tipo"], objetivo["meta_calorica"],
                objetivo["peso_deseado"], objetivo["fecha_inicio"]
            )
        )
        if self.guardar_datos():
            self.vista.informar("Registro exitoso", "Sus datos y objetivo fueron actualizados.")
            self.mostrar_seguimiento()

    def guardar_seguimiento(self):
        datos = self.vista.capturar_seguimiento()
        if datos["fecha"] > date.today():
            self.vista.advertir("La fecha de registro no puede ser futura.", "dtFechaRegistro")
            return
        if self.persona.buscar_evaluacion(datos["fecha"]) is not None:
            self.vista.advertir("Ya existe una evaluación registrada en esa fecha.", "dtFechaRegistro")
            return
        self.persona.agregar_evaluacion(datos["fecha"], datos["peso"], datos["observaciones"])
        if self.guardar_datos():
            self.vista.informar("Registro exitoso", "La evaluación fue guardada correctamente.")
            self.vista.limpiar_seguimiento()
            self.mostrar_seguimiento()

    def actualizar_imc(self):
        imc = self.persona.calcular_imc_actual(self.vista.dspnPesoRegistrado.value())
        self.vista.mostrar_imc(f"{imc:.2f} - {Persona.clasificar_imc(imc)}")

    def mostrar_seguimiento(self):
        self.actualizar_imc()
        evaluaciones = sorted(
            self.persona.evaluaciones,
            key=lambda e: e.fecha_registro,
            reverse=True
        )
        self.vista.cargar_historial(evaluaciones)
        objetivo = self.persona.objetivo
        peso = self.persona.obtener_ultimo_peso()
        if objetivo is None:
            self.vista.mostrar_estado_objetivo("Aún no tiene un objetivo nutricional definido.")
        elif peso is None:
            self.vista.mostrar_estado_objetivo(
                f"Objetivo: {objetivo.tipo_objetivo} (peso deseado {objetivo.peso_deseado:g} kg). Aún no hay evaluaciones."
            )
        elif objetivo.esta_cumplido(peso):
            self.vista.mostrar_estado_objetivo(
                f"Objetivo cumplido: peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg."
            )
        else:
            self.vista.mostrar_estado_objetivo(
                f"Objetivo en progreso ({objetivo.tipo_objetivo}): peso actual {peso:g} kg, peso deseado {objetivo.peso_deseado:g} kg."
            )
