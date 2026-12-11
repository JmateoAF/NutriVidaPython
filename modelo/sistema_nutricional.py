import os
import pickle
from functools import reduce

from modelo.administrador import Administrador

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE_SOBREPESO = 25


class SistemaNutricional:
    CARPETA_DATOS = os.path.join(RAIZ, "datos")
    ARCHIVO_PERSONAS = os.path.join(CARPETA_DATOS, "personas.dat")
    ARCHIVO_ALIMENTOS = os.path.join(CARPETA_DATOS, "alimentos.dat")
    ARCHIVO_ADMINISTRADORES = os.path.join(CARPETA_DATOS, "administradores.dat")

    def __init__(self):
        self.personas = {}  # clave: cédula
        self.catalogo_alimentos = {}  # clave: código
        self.administradores = {}  # clave: usuario

    # ---------------------------------------------------------------- autenticación y administradores
    def _asegurar_admin_por_defecto(self):
        if not self.administradores:
            admin = Administrador("admin", "Administrador", "1234", "Administrador General")
            self.administradores[admin.usuario] = admin
            self.serializar_administradores()

    def agregar_administrador(self, administrador):
        if administrador.usuario in self.administradores or administrador.usuario in self.personas:
            return False
        self.administradores[administrador.usuario] = administrador
        return True

    def iniciar_sesion(self, usuario, contrasena):
        cuenta = self.administradores.get(usuario)
        if cuenta is None:
            cuenta = self.personas.get(usuario)
        if cuenta is not None and cuenta.verificar_contrasena(contrasena):
            return cuenta
        return None

    # ---------------------------------------------------------------- personas
    def agregar_persona(self, persona):
        if persona.cedula in self.personas or persona.cedula in self.administradores:
            return False
        self.personas[persona.cedula] = persona
        return True

    def buscar_persona(self, cedula):
        return self.personas.get(cedula)

    def listar_personas(self):
        return list(self.personas.values())

    def modificar_persona(self, cedula, nombre, edad, estatura, sexo):
        persona = self.buscar_persona(cedula)
        if persona is None:
            return False
        persona.nombre = nombre
        persona.edad = edad
        persona.estatura = estatura
        persona.sexo = sexo
        persona.recalcular_imc_evaluaciones()
        return True

    def eliminar_persona(self, cedula):
        if cedula not in self.personas:
            return False
        self.personas.pop(cedula)
        return True

    # ---------------------------------------------------------------- alimentos
    def agregar_alimento(self, alimento):
        if alimento.codigo in self.catalogo_alimentos:
            return False
        self.catalogo_alimentos[alimento.codigo] = alimento
        return True

    def buscar_alimento(self, codigo):
        return self.catalogo_alimentos.get(codigo)

    def listar_alimentos(self):
        return list(self.catalogo_alimentos.values())

    def alimento_en_uso(self, codigo):
        for persona in self.personas.values():
            for registro in persona.registros:
                for detalle in registro.detalles:
                    if detalle.alimento_consumido.codigo == codigo:
                        return True
        return False

    def modificar_alimento(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, cantidad, es_alcoholica=False):
        alimento = self.buscar_alimento(codigo)
        if alimento is None:
            return False
        alimento.nombre = nombre
        alimento.calorias = calorias
        alimento.proteinas = proteinas
        alimento.carbohidratos = carbohidratos
        alimento.grasas = grasas
        alimento.establecer_cantidad(cantidad)
        if alimento.obtener_tipo() == "Bebida":
            alimento.es_alcoholica = es_alcoholica
        return True

    def eliminar_alimento(self, codigo):
        if codigo not in self.catalogo_alimentos or self.alimento_en_uso(codigo):
            return False
        self.catalogo_alimentos.pop(codigo)
        return True

    # ---------------------------------------------------------------- persistencia (3 archivos .dat)
    def serializar_personas(self):
        os.makedirs(self.CARPETA_DATOS, exist_ok=True)
        with open(self.ARCHIVO_PERSONAS, "wb") as archivo:
            pickle.dump(self.personas, archivo)

    def deserializar_personas(self):
        try:
            with open(self.ARCHIVO_PERSONAS, "rb") as archivo:
                self.personas = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.personas = {}

    def serializar_alimentos(self):
        os.makedirs(self.CARPETA_DATOS, exist_ok=True)
        with open(self.ARCHIVO_ALIMENTOS, "wb") as archivo:
            pickle.dump(self.catalogo_alimentos, archivo)

    def deserializar_alimentos(self):
        try:
            with open(self.ARCHIVO_ALIMENTOS, "rb") as archivo:
                self.catalogo_alimentos = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.catalogo_alimentos = {}

    def serializar_administradores(self):
        os.makedirs(self.CARPETA_DATOS, exist_ok=True)
        with open(self.ARCHIVO_ADMINISTRADORES, "wb") as archivo:
            pickle.dump(self.administradores, archivo)

    def deserializar_administradores(self):
        try:
            with open(self.ARCHIVO_ADMINISTRADORES, "rb") as archivo:
                self.administradores = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.administradores = {}
        self._asegurar_admin_por_defecto()

    def serializar_datos(self):
        self.serializar_personas()
        self.serializar_alimentos()
        self.serializar_administradores()

    def deserializar_datos(self):
        self.deserializar_personas()
        self.deserializar_alimentos()
        self.deserializar_administradores()

    # ---------------------------------------------------------------- reportes (Programación Funcional)
    def filtrar_personas_sobrepeso(self):
        """Reporte 1 (filtro): personas con IMC de sobrepeso u obesidad, de mayor a menor."""
        con_imc = filter(lambda p: p.obtener_imc_actual() is not None, self.listar_personas())
        sobrepeso = filter(lambda p: p.obtener_imc_actual() >= LIMITE_SOBREPESO, con_imc)
        return sorted(sobrepeso, key=lambda p: p.obtener_imc_actual(), reverse=True)

    def filtrar_historial_por_fecha(self, cedula, inicio, fin):
        """Reporte 2 (filtro): pares (fecha, DetalleConsumo) de una persona entre dos fechas."""
        persona = self.buscar_persona(cedula)
        if persona is None:
            return []
        en_rango = filter(lambda reg: inicio <= reg.fecha <= fin, persona.registros)
        ordenados = sorted(en_rango, key=lambda reg: reg.fecha)

        def juntar_detalles(acum, reg):
            pares = list(map(lambda det: (reg.fecha, det), reg.detalles))
            return acum + pares

        return reduce(juntar_detalles, ordenados, [])

    def agrupar_imc_por_sexo(self):
        """Reporte 3 (agrupación): {sexo: {clasificación IMC: [IMC de cada persona]}}."""
        evaluadas = filter(lambda p: p.obtener_imc_actual() is not None, self.listar_personas())

        def agrupar(grupos, persona):
            if persona.sexo not in grupos:
                grupos[persona.sexo] = {}
            categoria = persona.obtener_categoria_imc()
            if categoria not in grupos[persona.sexo]:
                grupos[persona.sexo][categoria] = []
            grupos[persona.sexo][categoria].append(persona.obtener_imc_actual())
            return grupos

        return reduce(agrupar, evaluadas, {})

    def _registros_hasta(self, cedula, fecha):
        persona = self.buscar_persona(cedula)
        if persona is None:
            return []
        hasta_fecha = filter(lambda reg: reg.fecha <= fecha, persona.registros)
        return sorted(hasta_fecha, key=lambda reg: reg.fecha)

    def calcular_calorias_acumuladas(self, cedula, fecha):
        """Reporte 4 (valor acumulado): total de calorías consumidas hasta la fecha."""
        registros = self._registros_hasta(cedula, fecha)
        total = reduce(lambda acum, reg: acum + reg.calcular_total_dia(), registros, 0.0)
        return round(total, 2)

    def calorias_acumuladas_por_dia(self, cedula, fecha):
        """Devuelve filas (fecha, calorías del día, calorías acumuladas) usando reduce."""
        registros = self._registros_hasta(cedula, fecha)

        def acumular(filas, reg):
            dia = reg.calcular_total_dia()
            anterior = filas[-1][2] if filas else 0.0
            return filas + [(reg.fecha, dia, round(anterior + dia, 2))]

        return reduce(acumular, registros, [])

    def calorias_por_tipo_comida(self, cedula, fecha):
        """Acumula calorías por tipo de comida para la gráfica del Reporte 4."""
        registros = self._registros_hasta(cedula, fecha)
        todos_detalles = reduce(lambda acum, reg: acum + reg.detalles, registros, [])

        def sumar_tipo(acum, detalle):
            tipo = detalle.tipo_comida
            acum[tipo] = round(acum.get(tipo, 0.0) + detalle.calcular_subtotal_calorias(), 2)
            return acum

        return reduce(sumar_tipo, todos_detalles, {})

    def evaluar_cumplimiento_general(self):
        """Reporte 5 (combinado): une persona, objetivo, evaluaciones y registros diarios."""
        return list(map(self._evaluar_persona, self.listar_personas()))

    @staticmethod
    def _evaluar_persona(persona):
        objetivo = persona.objetivo
        peso = persona.obtener_ultimo_peso()
        totales = list(map(lambda reg: reg.calcular_total_dia(), persona.registros))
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
        return {
            "persona": persona,
            "peso": peso,
            "dias": len(totales),
            "dias_en_meta": dias_en_meta,
            "promedio": round(promedio, 2),
            "estado": estado,
        }

    def evaluar_cumplimiento_persona(self, cedula):
        persona = self.buscar_persona(cedula)
        if persona is None:
            return []
        return [self._evaluar_persona(persona)]
