from functools import reduce
from itertools import chain

from controlador.controlador_base import ControladorBase

LIMITE_SOBREPESO = 25  # IMC desde el cual se considera sobrepeso (incluye obesidad)

def formatear_fecha(fecha):
    return fecha.strftime("%d/%m/%Y")

class ControladorReportes(ControladorBase):
    # (título, (usa persona, usa fecha inicial, usa fecha final))
    REPORTES = [
        ("1. Personas con sobrepeso u obesidad (filtro)", (False, False, False)),
        ("2. Historial de consumo por persona y fechas (filtro)", (True, True, True)),
        ("3. IMC agrupado por sexo (agrupación)", (False, False, False)),
        ("4. Calorías acumuladas de una persona (valor acumulado)", (True, False, True)),
        ("5. Cumplimiento de objetivos (combina persona, objetivo, seguimiento y consumo)", (False, False, False)),
    ]

    def __init__(self, modelo, vista):
        super().__init__(modelo, vista)
        self.vista.cargar_reportes([titulo for titulo, _ in self.REPORTES])
        self.vista.cargar_personas(self.modelo.listar_personas())
        self.vista.cmbReporte.currentIndexChanged.connect(self.seleccionar_opcion)
        self.vista.btnGenerar.clicked.connect(self.generar)
        self.seleccionar_opcion()

    # ---------------------------------------------------------------- reportes (lógica, sin interfaz)
    def filtrar_personas_sobrepeso(self):
        """Reporte 1 (filtro): personas cuyo último IMC es de sobrepeso u obesidad, de mayor a menor IMC."""
        con_imc = filter(lambda persona: persona.obtener_imc_actual() is not None, self.modelo.listar_personas())
        sobrepeso = filter(lambda persona: persona.obtener_imc_actual() >= LIMITE_SOBREPESO, con_imc)
        return sorted(sobrepeso, key=lambda persona: persona.obtener_imc_actual(), reverse=True)

    def filtrar_historial_por_fecha(self, cedula, inicio, fin):
        """Reporte 2 (filtro): pares (fecha, DetalleConsumo) de la persona entre dos fechas, en orden cronológico."""
        persona = self.modelo.buscar_persona(cedula)
        if persona is None:
            return []
        en_rango = filter(lambda registro: inicio <= registro.fecha <= fin, persona.registros)
        por_registro = map(lambda registro: [(registro.fecha, detalle) for detalle in registro.detalles],
                           sorted(en_rango, key=lambda registro: registro.fecha))
        return list(chain.from_iterable(por_registro))

    def agrupar_imc_por_sexo(self):
        """Reporte 3 (agrupación): {sexo: {clasificación IMC: [IMC de cada persona]}}."""
        evaluadas = filter(lambda persona: persona.obtener_imc_actual() is not None, self.modelo.listar_personas())

        def agrupar(grupos, persona):
            categorias = grupos.setdefault(persona.sexo, {})
            categorias.setdefault(persona.obtener_categoria_imc(), []).append(persona.obtener_imc_actual())
            return grupos

        return reduce(agrupar, evaluadas, {})

    def _registros_hasta(self, cedula, fecha):
        persona = self.modelo.buscar_persona(cedula)
        if persona is None:
            return []
        return sorted(filter(lambda registro: registro.fecha <= fecha, persona.registros), key=lambda registro: registro.fecha)

    def calcular_calorias_acumuladas(self, cedula, fecha):
        """Reporte 4 (valor acumulado): total de calorías consumidas desde el primer registro hasta la fecha."""
        total = reduce(lambda acum, registro: acum + registro.calcular_total_dia(), self._registros_hasta(cedula, fecha), 0.0)
        return round(total, 2)

    def calorias_acumuladas_por_dia(self, cedula, fecha):
        """Filas (fecha, calorías del día, calorías acumuladas) usando reduce para llevar el acumulado."""
        def acumular(filas, registro):
            dia = registro.calcular_total_dia()
            anterior = filas[-1][2] if filas else 0.0
            return filas + [(registro.fecha, dia, round(anterior + dia, 2))]

        return reduce(acumular, self._registros_hasta(cedula, fecha), [])

    def calorias_por_tipo_comida(self, cedula, fecha):
        detalles = chain.from_iterable(map(lambda registro: registro.detalles, self._registros_hasta(cedula, fecha)))
        return reduce(lambda acum, detalle: {**acum, detalle.tipo_comida: round(acum.get(detalle.tipo_comida, 0.0) + detalle.calcular_subtotal_calorias(), 2)},
                      detalles, {})

    def evaluar_cumplimiento_general(self):
        """Reporte 5 (combinado): une persona + objetivo + evaluaciones + registros diarios de cada persona."""
        return list(map(self._evaluar_persona, self.modelo.listar_personas()))

    @staticmethod
    def _evaluar_persona(persona):
        objetivo, peso = persona.objetivo, persona.obtener_ultimo_peso()
        totales = list(map(lambda registro: registro.calcular_total_dia(), persona.registros))
        dias_en_meta = len(list(filter(objetivo.calorias_en_meta, totales))) if objetivo else 0
        promedio = reduce(lambda acum, total: acum + total, totales, 0.0) / len(totales) if totales else 0.0
        if objetivo is None:
            estado = "Sin objetivo"
        elif peso is None:
            estado = "Sin evaluación"
        elif objetivo.esta_cumplido(peso):
            estado = "Objetivo cumplido"
        else:
            estado = "En progreso"
        return {"persona": persona, "peso": peso, "dias": len(totales), "dias_en_meta": dias_en_meta,
                "promedio": round(promedio, 2), "estado": estado}

    # ---------------------------------------------------------------- interfaz
    def seleccionar_opcion(self):
        indice = self.vista.opcion_actual()
        self.vista.configurar_parametros(*(self.REPORTES[indice][1] if indice is not None else (False, False, False)))
        self.vista.mostrar_resultados([], [], "Seleccione un reporte y presione Generar.")
        self.vista.limpiar_grafica()

    def generar(self):
        indice = self.vista.opcion_actual()
        if indice is None:
            self.vista.advertir("Debe seleccionar un reporte.", "cmbReporte")
            return
        cedula, inicio, fin = self.vista.capturar_parametros()
        usa_persona, usa_inicio, _ = self.REPORTES[indice][1]
        if usa_persona and cedula is None:
            self.vista.advertir("Debe seleccionar una persona.", "cmbPersona")
            return
        if usa_inicio and inicio > fin:
            self.vista.advertir("La fecha inicial no puede ser mayor que la final.", "dtFechaInicio")
            return
        self.vista.limpiar_grafica()
        [self._reporte_sobrepeso, self._reporte_historial, self._reporte_imc_sexo,
         self._reporte_calorias, self._reporte_cumplimiento][indice](cedula, inicio, fin)

    def _reporte_sobrepeso(self, cedula, inicio, fin):
        personas = self.filtrar_personas_sobrepeso()
        filas = list(map(lambda p: (p.cedula, p.nombre, p.sexo, p.edad, f"{p.obtener_ultimo_peso():.1f}", p.obtener_imc_actual(),
                                    p.obtener_categoria_imc(), p.objetivo.tipo_objetivo if p.objetivo else "-"), personas))
        resumen = (f"{len(personas)} de {len(self.modelo.personas)} persona(s) registrada(s) presentan sobrepeso u obesidad (IMC ≥ {LIMITE_SOBREPESO})."
                   if personas else "Ninguna persona evaluada presenta sobrepeso u obesidad.")
        self.vista.mostrar_resultados(["Cédula", "Nombre", "Sexo", "Edad", "Peso (kg)", "IMC", "Clasificación", "Objetivo"], filas, resumen)

    def _reporte_historial(self, cedula, inicio, fin):
        pares = self.filtrar_historial_por_fecha(cedula, inicio, fin)
        filas = list(map(lambda par: (formatear_fecha(par[0]), par[1].tipo_comida, par[1].alimento_consumido.nombre,
                                      par[1].cantidad_porciones, par[1].calcular_subtotal_calorias()), pares))
        total = reduce(lambda acum, par: acum + par[1].calcular_subtotal_calorias(), pares, 0.0)
        nombre = self.modelo.buscar_persona(cedula).nombre
        resumen = (f"{nombre}: {len(pares)} consumo(s) entre {formatear_fecha(inicio)} y {formatear_fecha(fin)}, en total {total:.2f} kcal."
                   if pares else f"{nombre} no tiene consumos entre {formatear_fecha(inicio)} y {formatear_fecha(fin)}.")
        self.vista.mostrar_resultados(["Fecha", "Tipo de comida", "Alimento", "Porciones", "Calorías"], filas, resumen)

    def _reporte_imc_sexo(self, cedula, inicio, fin):
        grupos = self.agrupar_imc_por_sexo()
        filas = [(sexo, categoria, len(imcs), round(sum(imcs) / len(imcs), 2))
                 for sexo, categorias in sorted(grupos.items()) for categoria, imcs in categorias.items()]
        por_categoria = reduce(lambda acum, fila: {**acum, fila[1]: acum.get(fila[1], 0) + fila[2]}, filas, {})
        evaluadas = sum(por_categoria.values())
        resumen = f"{evaluadas} persona(s) con IMC calculado, agrupadas por sexo y clasificación." if filas else "No hay personas con evaluación de seguimiento."
        self.vista.mostrar_resultados(["Sexo", "Clasificación IMC", "Cantidad de personas", "IMC promedio"], filas, resumen)
        self.vista.dibujar_grafica_circular(por_categoria, "Personas por clasificación de IMC")

    def _reporte_calorias(self, cedula, inicio, fin):
        filas = list(map(lambda fila: (formatear_fecha(fila[0]), fila[1], fila[2]), self.calorias_acumuladas_por_dia(cedula, fin)))
        total = self.calcular_calorias_acumuladas(cedula, fin)
        nombre = self.modelo.buscar_persona(cedula).nombre
        resumen = (f"{nombre}: {total:.2f} kcal acumuladas en {len(filas)} día(s) hasta el {formatear_fecha(fin)}."
                   if filas else f"{nombre} no tiene consumos hasta el {formatear_fecha(fin)}.")
        self.vista.mostrar_resultados(["Fecha", "Calorías del día", "Calorías acumuladas"], filas, resumen)
        self.vista.dibujar_grafica_circular(self.calorias_por_tipo_comida(cedula, fin), "Calorías por tipo de comida")

    def _reporte_cumplimiento(self, cedula, inicio, fin):
        evaluaciones = self.evaluar_cumplimiento_general()
        filas = list(map(lambda e: (e["persona"].cedula, e["persona"].nombre,
                                    e["persona"].objetivo.tipo_objetivo if e["persona"].objetivo else "-",
                                    f"{e['peso']:.1f}" if e["peso"] is not None else "-",
                                    f"{e['persona'].objetivo.peso_deseado:g}" if e["persona"].objetivo else "-",
                                    e["dias"], e["dias_en_meta"], e["promedio"], e["estado"]), evaluaciones))
        cumplidos = len(list(filter(lambda e: e["estado"] == "Objetivo cumplido", evaluaciones)))
        resumen = f"{cumplidos} de {len(evaluaciones)} persona(s) han cumplido su objetivo de peso." if evaluaciones else "No hay personas registradas."
        self.vista.mostrar_resultados(["Cédula", "Nombre", "Objetivo", "Peso actual (kg)", "Peso deseado (kg)", "Días registrados",
                                       "Días en meta calórica", "Promedio kcal/día", "Estado"], filas, resumen)
