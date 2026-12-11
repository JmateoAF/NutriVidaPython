from datetime import date

from controlador.controlador_base import ControladorBase
from modelo.detalle_consumo import DetalleConsumo
from modelo.registro_diario import RegistroDiario


class ControladorConsumo(ControladorBase):
    def __init__(self, modelo, vista, persona_actual=None):
        super().__init__(modelo, vista)
        self.persona_actual = persona_actual

        if self.persona_actual is not None:
            self.vista.fijar_persona(self.persona_actual)
        else:
            self.vista.cargar_personas(self.modelo.listar_personas())
        self.vista.cargar_alimentos(self.modelo.listar_alimentos())

        self.vista.btnAgregar.clicked.connect(self.agregar)
        self.vista.btnQuitar.clicked.connect(self.quitar)
        self.vista.cmbPersona.currentIndexChanged.connect(self.cargar_registro)
        self.vista.dtFecha.dateChanged.connect(self.cargar_registro)
        self.vista.tblDetalle.itemSelectionChanged.connect(self.habilitar_quitar)

        self.cargar_registro()

    def mostrar(self):
        if self.persona_actual is not None:
            if not self.modelo.catalogo_alimentos:
                self.vista.informar("Datos insuficientes", "Aún no existen alimentos registrados en el catálogo.")
                return
        elif not self.modelo.personas or not self.modelo.catalogo_alimentos:
            self.vista.informar("Datos insuficientes", "Primero debe registrar al menos una persona y un alimento.")
            return
        super().mostrar()

    def crear_registro_diario(self, cedula, fecha):
        persona = self.modelo.buscar_persona(cedula)
        if persona is None or persona.buscar_registro(fecha) is not None:
            return False
        persona.agregar_registro(RegistroDiario(fecha))
        return True

    def agregar_detalle(self, cedula, fecha, alimento, cantidad, tipo_comida):
        persona = self.modelo.buscar_persona(cedula) if cedula else None
        if persona is None:
            return self.vista.advertir("Debe seleccionar una persona.", "cmbPersona")
        if fecha > date.today():
            return self.vista.advertir("La fecha no puede ser futura.", "dtFecha")
        if not tipo_comida:
            return self.vista.advertir("Debe seleccionar el tipo de comida.", "cmbTipoComida")
        if alimento is None:
            return self.vista.advertir("Debe seleccionar un alimento.", "cmbAlimento")
        if cantidad <= 0:
            return self.vista.advertir("Las porciones deben ser mayores que cero.", "spnPorciones")
        self.crear_registro_diario(cedula, fecha)
        persona.buscar_registro(fecha).agregar_detalle(DetalleConsumo(tipo_comida, cantidad, alimento))
        return self.guardar_datos()

    def quitar_detalle(self, cedula, fecha, indice):
        persona = self.modelo.buscar_persona(cedula) if cedula else None
        registro = persona.buscar_registro(fecha) if persona else None
        if registro is None or not registro.quitar_detalle(indice):
            return self.vista.advertir("No se encontró el detalle a quitar.")
        return self.guardar_datos()

    def agregar(self):
        detalle = self.vista.capturar_detalle()
        alimento = self.modelo.buscar_alimento(detalle["codigo_alimento"]) if detalle["codigo_alimento"] else None
        if self.agregar_detalle(
            self.vista.cedula_actual(),
            self.vista.fecha_actual(),
            alimento,
            detalle["porciones"],
            detalle["tipo_comida"]
        ):
            self.cargar_registro()

    def quitar(self):
        indice = self.vista.indice_detalle_seleccionado()
        if indice is None:
            return
        if self.quitar_detalle(self.vista.cedula_actual(), self.vista.fecha_actual(), indice):
            self.cargar_registro()

    def habilitar_quitar(self):
        self.vista.btnQuitar.setEnabled(self.vista.indice_detalle_seleccionado() is not None)

    def cargar_registro(self):
        persona = self.modelo.buscar_persona(self.vista.cedula_actual() or "")
        registro = persona.buscar_registro(self.vista.fecha_actual()) if persona else None
        detalles = registro.detalles if registro else []
        total = registro.calcular_total_dia() if registro else 0.0
        self.vista.cargar_detalles(detalles)

        objetivo = persona.objetivo if persona else None
        if persona is None:
            self.vista.mostrar_totales(total, "Meta diaria: -", "")
        elif objetivo is None:
            self.vista.mostrar_totales(total, "Meta diaria: sin objetivo definido", "")
        else:
            meta = f"Meta diaria: {objetivo.meta_calorica_diaria:g} kcal ({objetivo.tipo_objetivo})"
            diferencia = round(total - objetivo.meta_calorica_diaria, 2)
            if not detalles:
                self.vista.mostrar_totales(total, meta, "Sin consumo registrado")
            elif objetivo.calorias_en_meta(total):
                self.vista.mostrar_totales(total, meta, "Dentro de la meta")
            elif diferencia > 0:
                self.vista.mostrar_totales(total, meta, f"Excede la meta en {diferencia:g} kcal")
            else:
                self.vista.mostrar_totales(total, meta, f"Faltan {-diferencia:g} kcal para la meta")
