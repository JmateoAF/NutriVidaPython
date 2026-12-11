from functools import reduce

from controlador.controlador_base import ControladorBase
from modelo.sistema_nutricional import LIMITE_SOBREPESO


def formatear_fecha(fecha):
    return fecha.strftime("%d/%m/%Y")


class ControladorReportes(ControladorBase):
    # (clave, título, (usa persona, usa fecha inicial, usa fecha final))
    REPORTES_ADMIN = [
        ("sobrepeso", "1. Personas con sobrepeso u obesidad (filtro)", (False, False, False)),
        ("historial", "2. Historial de consumo por persona y fechas (filtro)", (True, True, True)),
        ("imc_sexo", "3. IMC agrupado por sexo (agrupación)", (False, False, False)),
        ("calorias", "4. Calorías acumuladas de una persona (valor acumulado)", (True, False, True)),
        ("cumplimiento", "5. Cumplimiento de objetivos (combina persona, objetivo, seguimiento y consumo)", (False, False, False)),
    ]

    REPORTES_USUARIO = [
        ("historial", "1. Mi historial de consumo por fechas (filtro)", (False, True, True)),
        ("calorias", "2. Mis calorías acumuladas (valor acumulado)", (False, False, True)),
        ("cumplimiento_usuario", "3. Mi cumplimiento de objetivo (combinado)", (False, False, False)),
    ]

    def __init__(self, modelo, vista, persona_actual=None):
        super().__init__(modelo, vista)
        self.persona_actual = persona_actual
        if self.persona_actual is not None:
            self.reportes_activos = self.REPORTES_USUARIO
            self.vista.ocultar_selector_persona()
        else:
            self.reportes_activos = self.REPORTES_ADMIN
            self.vista.cargar_personas(self.modelo.listar_personas())

        titulos = list(map(lambda item: item[1], self.reportes_activos))
        self.vista.cargar_reportes(titulos)
        self.vista.cmbReporte.currentIndexChanged.connect(self.seleccionar_opcion)
        self.vista.btnGenerar.clicked.connect(self.generar)
        self.seleccionar_opcion()

    def seleccionar_opcion(self):
        indice = self.vista.opcion_actual()
        if indice is not None:
            usa_persona, usa_inicio, usa_fin = self.reportes_activos[indice][2]
        else:
            usa_persona, usa_inicio, usa_fin = False, False, False
        self.vista.configurar_parametros(usa_persona, usa_inicio, usa_fin)
        self.vista.mostrar_resultados([], [], "Seleccione un reporte y presione Generar.")
        self.vista.limpiar_grafica()

    def generar(self):
        indice = self.vista.opcion_actual()
        if indice is None:
            self.vista.advertir("Debe seleccionar un reporte.", "cmbReporte")
            return
        clave = self.reportes_activos[indice][0]
        usa_persona, usa_inicio, _ = self.reportes_activos[indice][2]
        cedula, inicio, fin = self.vista.capturar_parametros()
        if self.persona_actual is not None:
            cedula = self.persona_actual.cedula
        if usa_persona and cedula is None:
            self.vista.advertir("Debe seleccionar una persona.", "cmbPersona")
            return
        if usa_inicio and inicio > fin:
            self.vista.advertir("La fecha inicial no puede ser mayor que la final.", "dtFechaInicio")
            return
        self.vista.limpiar_grafica()

        if clave == "sobrepeso":
            self._reporte_sobrepeso()
        elif clave == "historial":
            self._reporte_historial(cedula, inicio, fin)
        elif clave == "imc_sexo":
            self._reporte_imc_sexo()
        elif clave == "calorias":
            self._reporte_calorias(cedula, fin)
        elif clave == "cumplimiento":
            self._reporte_cumplimiento()
        elif clave == "cumplimiento_usuario":
            self._reporte_cumplimiento(self.persona_actual.cedula)

    def _reporte_sobrepeso(self):
        personas = self.modelo.filtrar_personas_sobrepeso()
        filas = list(map(
            lambda p: (
                p.cedula, p.nombre, p.sexo, p.edad,
                f"{p.obtener_ultimo_peso():.1f}", p.obtener_imc_actual(),
                p.obtener_categoria_imc(), p.objetivo.tipo_objetivo if p.objetivo else "-"
            ),
            personas
        ))
        if personas:
            resumen = f"{len(personas)} de {len(self.modelo.personas)} persona(s) registrada(s) presentan sobrepeso u obesidad (IMC >= {LIMITE_SOBREPESO})."
        else:
            resumen = "Ninguna persona evaluada presenta sobrepeso u obesidad."
        self.vista.mostrar_resultados(
            ["Cédula", "Nombre", "Sexo", "Edad", "Peso (kg)", "IMC", "Clasificación", "Objetivo"],
            filas,
            resumen
        )
        etiquetas = []
        valores = []
        for p in personas:
            etiquetas.append(p.nombre)
            valores.append(p.obtener_imc_actual())
        self.vista.dibujar_grafica_barras(etiquetas, valores, "IMC - Personas con sobrepeso u obesidad", "IMC")

    def _reporte_historial(self, cedula, inicio, fin):
        pares = self.modelo.filtrar_historial_por_fecha(cedula, inicio, fin)
        filas = list(map(
            lambda par: (
                formatear_fecha(par[0]), par[1].tipo_comida, par[1].alimento_consumido.nombre,
                par[1].cantidad_porciones, par[1].calcular_subtotal_calorias()
            ),
            pares
        ))
        total = reduce(lambda acum, par: acum + par[1].calcular_subtotal_calorias(), pares, 0.0)
        nombre = self.modelo.buscar_persona(cedula).nombre
        if pares:
            resumen = f"{nombre}: {len(pares)} consumo(s) entre {formatear_fecha(inicio)} y {formatear_fecha(fin)}, en total {total:.2f} kcal."
        else:
            resumen = f"{nombre} no tiene consumos entre {formatear_fecha(inicio)} y {formatear_fecha(fin)}."
        self.vista.mostrar_resultados(
            ["Fecha", "Tipo de comida", "Alimento", "Porciones", "Calorías"],
            filas,
            resumen
        )

    def _reporte_imc_sexo(self):
        grupos = self.modelo.agrupar_imc_por_sexo()
        filas = []
        por_categoria = {}
        for sexo in sorted(grupos.keys()):
            for categoria, imcs in grupos[sexo].items():
                promedio = round(sum(imcs) / len(imcs), 2)
                filas.append((sexo, categoria, len(imcs), promedio))
                por_categoria[categoria] = por_categoria.get(categoria, 0) + len(imcs)
        evaluadas = sum(por_categoria.values())
        if filas:
            resumen = f"{evaluadas} persona(s) con IMC calculado, agrupadas por sexo y clasificación."
        else:
            resumen = "No hay personas con evaluación de seguimiento."
        self.vista.mostrar_resultados(
            ["Sexo", "Clasificación IMC", "Cantidad de personas", "IMC promedio"],
            filas,
            resumen
        )
        self.vista.dibujar_grafica_circular(por_categoria, "Personas por clasificación de IMC")

    def _reporte_calorias(self, cedula, fin):
        filas_crudas = self.modelo.calorias_acumuladas_por_dia(cedula, fin)
        filas = list(map(lambda fila: (formatear_fecha(fila[0]), fila[1], fila[2]), filas_crudas))
        total = self.modelo.calcular_calorias_acumuladas(cedula, fin)
        nombre = self.modelo.buscar_persona(cedula).nombre
        if filas:
            resumen = f"{nombre}: {total:.2f} kcal acumuladas en {len(filas)} día(s) hasta el {formatear_fecha(fin)}."
        else:
            resumen = f"{nombre} no tiene consumos hasta el {formatear_fecha(fin)}."
        self.vista.mostrar_resultados(
            ["Fecha", "Calorías del día", "Calorías acumuladas"],
            filas,
            resumen
        )
        self.vista.dibujar_grafica_circular(
            self.modelo.calorias_por_tipo_comida(cedula, fin),
            "Calorías por tipo de comida"
        )

    def _reporte_cumplimiento(self, cedula=None):
        if cedula is not None:
            evaluaciones = self.modelo.evaluar_cumplimiento_persona(cedula)
        else:
            evaluaciones = self.modelo.evaluar_cumplimiento_general()

        filas = list(map(
            lambda e: (
                e["persona"].cedula,
                e["persona"].nombre,
                e["persona"].objetivo.tipo_objetivo if e["persona"].objetivo else "-",
                f"{e['peso']:.1f}" if e["peso"] is not None else "-",
                f"{e['persona'].objetivo.peso_deseado:g}" if e["persona"].objetivo else "-",
                e["dias"],
                e["dias_en_meta"],
                e["promedio"],
                e["estado"],
            ),
            evaluaciones
        ))
        if cedula is not None and evaluaciones:
            resumen = f"Estado de {evaluaciones[0]['persona'].nombre}: {evaluaciones[0]['estado']}."
        elif evaluaciones:
            cumplidos = len(list(filter(lambda e: e["estado"] == "Objetivo cumplido", evaluaciones)))
            resumen = f"{cumplidos} de {len(evaluaciones)} persona(s) han cumplido su objetivo de peso."
        else:
            resumen = "No hay personas registradas."
        self.vista.mostrar_resultados(
            [
                "Cédula", "Nombre", "Objetivo", "Peso actual (kg)",
                "Peso deseado (kg)", "Días registrados", "Días en meta calórica",
                "Promedio kcal/día", "Estado"
            ],
            filas,
            resumen
        )
