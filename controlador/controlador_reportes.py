from functools import reduce

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHeaderView, QTableWidgetItem

def formatear_fecha(fecha):
    return fecha.strftime("%d/%m/%Y")

class ControladorReportes:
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
        self.modelo = modelo
        self.vista = vista
        self.persona_actual = persona_actual

        if self.persona_actual is not None:
            self.reportes_activos = self.REPORTES_USUARIO
            self.vista.lblPersona.setVisible(False)
            self.vista.cmbPersona.setVisible(False)
        else:
            self.reportes_activos = self.REPORTES_ADMIN

            for persona in self.modelo.listar_personas():
                self.vista.cmbPersona.addItem(f"{persona.cedula} - {persona.nombre}", persona.cedula)

        for indice, reporte in enumerate(self.reportes_activos):
            self.vista.cmbReporte.addItem(reporte[1], indice)

        self.vista.cmbReporte.currentIndexChanged.connect(self.seleccionar_opcion)
        self.vista.btnGenerar.clicked.connect(self.generar)
        self.vista.btnSalir.clicked.connect(self.vista.close)

        self.seleccionar_opcion()

    def mostrar_reportes(self):
        self.vista.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.vista.show()

    def mostrar_resultados(self, encabezados, filas, resumen):
        self.vista.tblResultados.setColumnCount(len(encabezados))
        self.vista.tblResultados.setHorizontalHeaderLabels(encabezados)
        self.vista.tblResultados.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.vista.tblResultados.horizontalHeader().setStretchLastSection(True)
        self.vista.tblResultados.setRowCount(len(filas))

        for fila, datos in enumerate(filas):
            for columna, informacion in enumerate(datos):
                self.vista.tblResultados.setItem(fila, columna, QTableWidgetItem(str(informacion)))

        self.vista.lblResumen.setText(resumen)

    def seleccionar_opcion(self):
        indice = self.vista.cmbReporte.currentData()

        if indice is not None: usa_persona, usa_inicio, usa_fin = self.reportes_activos[indice][2]
        else: usa_persona, usa_inicio, usa_fin = False, False, False

        self.vista.cmbPersona.setEnabled(usa_persona)
        self.vista.lblPersona.setEnabled(usa_persona)
        self.vista.dtFechaInicio.setEnabled(usa_inicio)
        self.vista.lblFechaInicio.setEnabled(usa_inicio)
        self.vista.dtFechaFin.setEnabled(usa_fin)
        self.vista.lblFechaFin.setEnabled(usa_fin)

        self.mostrar_resultados([], [], "Seleccione un reporte y presione Generar.")
        self.vista.limpiar_grafica()

    def generar(self):
        indice = self.vista.cmbReporte.currentData()

        if indice is None: return self.vista.advertir("Debe seleccionar un reporte.", self.vista.cmbReporte)

        clave = self.reportes_activos[indice][0]
        usa_persona, usa_inicio, _ = self.reportes_activos[indice][2]
        cedula = self.vista.cmbPersona.currentData()
        inicio = self.vista.dtFechaInicio.date().toPyDate()
        fin = self.vista.dtFechaFin.date().toPyDate()

        if self.persona_actual is not None: cedula = self.persona_actual.cedula
        if usa_persona and cedula is None: return self.vista.advertir("Debe seleccionar una persona.", self.vista.cmbPersona)
        if usa_inicio and inicio > fin: return self.vista.advertir("La fecha inicial no puede ser mayor que la final.", self.vista.dtFechaInicio)

        self.vista.limpiar_grafica()

        if clave == "sobrepeso":
            self.reporte_sobrepeso()
        elif clave == "historial":
            self.reporte_historial(cedula, inicio, fin)
        elif clave == "imc_sexo":
            self.reporte_imc_sexo()
        elif clave == "calorias":
            self.reporte_calorias(cedula, fin)
        elif clave == "cumplimiento":
            self.reporte_cumplimiento()
        elif clave == "cumplimiento_usuario":
            self.reporte_cumplimiento(self.persona_actual.cedula)

        return None

    def reporte_sobrepeso(self):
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
            resumen = f"{len(personas)} de {len(self.modelo.personas)} persona(s) registrada(s) presentan sobrepeso u obesidad (IMC >= {self.modelo.LIMITE_SOBREPESO})."
        else:
            resumen = "Ninguna persona evaluada presenta sobrepeso u obesidad."
        self.mostrar_resultados(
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

    def reporte_historial(self, cedula, inicio, fin):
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
        self.mostrar_resultados(
            ["Fecha", "Tipo de comida", "Alimento", "Porciones", "Calorías"],
            filas,
            resumen
        )

    def reporte_imc_sexo(self):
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
        self.mostrar_resultados(
            ["Sexo", "Clasificación IMC", "Cantidad de personas", "IMC promedio"],
            filas,
            resumen
        )
        self.vista.dibujar_grafica_circular(por_categoria, "Personas por clasificación de IMC")

    def reporte_calorias(self, cedula, fin):
        filas_crudas = self.modelo.calorias_acumuladas_por_dia(cedula, fin)
        filas = list(map(lambda fila: (formatear_fecha(fila[0]), fila[1], fila[2]), filas_crudas))
        total = self.modelo.calcular_calorias_acumuladas(cedula, fin)
        nombre = self.modelo.buscar_persona(cedula).nombre
        if filas:
            resumen = f"{nombre}: {total:.2f} kcal acumuladas en {len(filas)} día(s) hasta el {formatear_fecha(fin)}."
        else:
            resumen = f"{nombre} no tiene consumos hasta el {formatear_fecha(fin)}."
        self.mostrar_resultados(
            ["Fecha", "Calorías del día", "Calorías acumuladas"],
            filas,
            resumen
        )
        self.vista.dibujar_grafica_circular(
            self.modelo.calorias_por_tipo_comida(cedula, fin),
            "Calorías por tipo de comida"
        )

    def reporte_cumplimiento(self, cedula=None):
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
        self.mostrar_resultados(
            [
                "Cédula", "Nombre", "Objetivo", "Peso actual (kg)",
                "Peso deseado (kg)", "Días registrados", "Días en meta calórica",
                "Promedio kcal/día", "Estado"
            ],
            filas,
            resumen
        )