import os
import pickle
from functools import reduce

from modelo.administrador import Administrador
from modelo.bebida import Bebida
from modelo.comida_solida import ComidaSolida
from modelo.registro_diario import RegistroDiario


class SistemaNutricional:
    LIMITE_SOBREPESO = 25

    def __init__(self):
        self.personas = {}
        self.catalogo_alimentos = {}
        self.administradores = {}

    def asegurar_admin_por_defecto(self):
        if not self.administradores:
            admin = Administrador("admin", "Administrador", "1234", "Administrador General")
            self.administradores[admin.usuario] = admin
            self.serializar_administradores()

    def asegurar_alimentos_por_defecto(self):
        if not self.catalogo_alimentos:
            alimentos_base = [
                ComidaSolida("A001", "Pechuga de pollo a la plancha", 165, 31, 0, 3.6, 100),
                ComidaSolida("A002", "Arroz blanco cocido", 195, 4, 42, 0.4, 150),
                ComidaSolida("A003", "Ensalada verde con tomate", 45, 2, 8, 0.5, 150),
                ComidaSolida("A004", "Huevo cocido", 78, 6.3, 0.6, 5.3, 50),
                ComidaSolida("A005", "Avena cocida", 150, 5, 27, 2.5, 200),
                ComidaSolida("A006", "Manzana mediana", 95, 0.5, 25, 0.3, 180),
                ComidaSolida("A007", "Pan integral", 130, 5, 24, 2, 50),
                Bebida("B001", "Agua natural", 0, 0, 0, 0, 250, False),
                Bebida("B002", "Jugo de naranja natural", 110, 1.7, 26, 0.5, 250, False),
                Bebida("B003", "Leche semidescremada", 120, 8, 12, 4.5, 250, False),
            ]
            for alimento in alimentos_base:
                self.catalogo_alimentos[alimento.codigo] = alimento
            self.serializar_alimentos()

    def iniciar_sesion(self, usuario, contrasena):
        cuenta = self.administradores.get(usuario)

        if cuenta is None: cuenta = self.personas.get(usuario)
        if cuenta is not None and cuenta.verificar_contrasena(contrasena): return cuenta

        return None

    def agregar_persona(self, persona):
        if persona.cedula in self.personas or persona.cedula in self.administradores: return False

        self.personas[persona.cedula] = persona
        return self.serializar_personas()

    def buscar_persona(self, cedula):
        return self.personas.get(cedula)

    def listar_personas(self):
        return list(self.personas.values())

    def modificar_persona(self, cedula, nombre, edad, estatura, sexo):
        persona = self.buscar_persona(cedula)

        if persona is None: return False

        persona.nombre = nombre
        persona.edad = edad
        persona.estatura = estatura
        persona.sexo = sexo
        persona.recalcular_imc_evaluaciones()
        return self.serializar_personas()

    def eliminar_persona(self, cedula):
        if cedula not in self.personas: return False

        self.personas.pop(cedula)
        return self.serializar_personas()

    def establecer_objetivo(self, cedula, objetivo):
        persona = self.buscar_persona(cedula)

        if persona is None: return False

        persona.establecer_objetivo(objetivo)
        return self.serializar_personas()

    def agregar_evaluacion(self, cedula, fecha, peso, observaciones):
        persona = self.buscar_persona(cedula)

        if persona is None or persona.buscar_evaluacion(fecha) is not None: return False

        persona.agregar_evaluacion(fecha, peso, observaciones)
        return self.serializar_personas()

    def agregar_detalle_consumo(self, cedula, fecha, detalle):
        persona = self.buscar_persona(cedula)

        if persona is None: return False

        registro = persona.buscar_registro(fecha)

        if registro is None:
            registro = RegistroDiario(fecha)
            persona.agregar_registro(registro)

        registro.agregar_detalle(detalle)
        return self.serializar_personas()

    def quitar_detalle_consumo(self, cedula, fecha, indice):
        persona = self.buscar_persona(cedula)
        registro = persona.buscar_registro(fecha) if persona else None

        if registro is None or not registro.quitar_detalle(indice): return False

        return self.serializar_personas()

    def agregar_alimento(self, alimento):
        if alimento.codigo in self.catalogo_alimentos: return False

        self.catalogo_alimentos[alimento.codigo] = alimento
        return self.serializar_alimentos()

    def buscar_alimento(self, codigo):
        return self.catalogo_alimentos.get(codigo)

    def listar_alimentos(self):
        return list(self.catalogo_alimentos.values())

    def alimento_en_uso(self, codigo):
        for persona in self.personas.values():
            for registro in persona.registros:
                for detalle in registro.detalles:
                    if detalle.alimento_consumido.codigo == codigo: return True

        return False

    def modificar_alimento(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, cantidad, es_alcoholica=False):
        alimento = self.buscar_alimento(codigo)

        if alimento is None: return False

        alimento.nombre = nombre
        alimento.calorias = calorias
        alimento.proteinas = proteinas
        alimento.carbohidratos = carbohidratos
        alimento.grasas = grasas
        alimento.establecer_cantidad(cantidad)

        if alimento.obtener_tipo() == "Bebida": alimento.es_alcoholica = es_alcoholica

        return self.serializar_alimentos()

    def eliminar_alimento(self, codigo):
        if codigo not in self.catalogo_alimentos or self.alimento_en_uso(codigo): return False

        self.catalogo_alimentos.pop(codigo)
        return self.serializar_alimentos()

    def serializar_personas(self):
        try:
            os.makedirs("datos", exist_ok=True)
            with open("datos/personas.dat", "wb") as archivo:
                pickle.dump(self.personas, archivo)
            return True
        except (OSError, pickle.PickleError):
            return False

    def deserializar_personas(self):
        try:
            with open("datos/personas.dat", "rb") as archivo:
                self.personas = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.personas = {}

    def serializar_alimentos(self):
        try:
            os.makedirs("datos", exist_ok=True)
            with open("datos/alimentos.dat", "wb") as archivo:
                pickle.dump(self.catalogo_alimentos, archivo)
            return True
        except (OSError, pickle.PickleError):
            return False

    def deserializar_alimentos(self):
        try:
            with open("datos/alimentos.dat", "rb") as archivo:
                self.catalogo_alimentos = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.catalogo_alimentos = {}

        self.asegurar_alimentos_por_defecto()

    def serializar_administradores(self):
        try:
            os.makedirs("datos", exist_ok=True)
            with open("datos/administradores.dat", "wb") as archivo:
                pickle.dump(self.administradores, archivo)
            return True
        except (OSError, pickle.PickleError):
            return False

    def deserializar_administradores(self):
        try:
            with open("datos/administradores.dat", "rb") as archivo:
                self.administradores = pickle.load(archivo)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.administradores = {}

        self.asegurar_admin_por_defecto()

    def deserializar_datos(self):
        self.deserializar_personas()
        self.deserializar_alimentos()
        self.deserializar_administradores()

    def filtrar_personas_sobrepeso(self):
        con_imc = filter(lambda p: p.obtener_imc_actual() is not None, self.listar_personas())
        sobrepeso = filter(lambda p: p.obtener_imc_actual() >= self.LIMITE_SOBREPESO, con_imc)

        return sorted(sobrepeso, key=lambda p: p.obtener_imc_actual(), reverse=True)

    def filtrar_historial_por_fecha(self, cedula, inicio, fin):
        persona = self.buscar_persona(cedula)

        if persona is None: return []

        en_rango = filter(lambda reg: inicio <= reg.fecha <= fin, persona.registros)
        ordenados = sorted(en_rango, key=lambda reg: reg.fecha)

        def juntar_detalles(acum, reg):
            pares = list(map(lambda det: (reg.fecha, det), reg.detalles))

            return acum + pares

        return reduce(juntar_detalles, ordenados, [])

    def agrupar_imc_por_sexo(self):
        evaluadas = filter(lambda p: p.obtener_imc_actual() is not None, self.listar_personas())

        def agrupar(grupos, persona):
            if persona.sexo not in grupos: grupos[persona.sexo] = {}

            categoria = persona.obtener_categoria_imc()

            if categoria not in grupos[persona.sexo]: grupos[persona.sexo][categoria] = []

            grupos[persona.sexo][categoria].append(persona.obtener_imc_actual())

            return grupos

        return reduce(agrupar, evaluadas, {})

    def registros_hasta(self, cedula, fecha):
        persona = self.buscar_persona(cedula)

        if persona is None: return []

        hasta_fecha = filter(lambda reg: reg.fecha <= fecha, persona.registros)

        return sorted(hasta_fecha, key=lambda reg: reg.fecha)

    def calcular_calorias_acumuladas(self, cedula, fecha):
        registros = self.registros_hasta(cedula, fecha)
        total = reduce(lambda acum, reg: acum + reg.calcular_total_dia(), registros, 0.0)

        return round(total, 2)

    def calorias_acumuladas_por_dia(self, cedula, fecha):
        registros = self.registros_hasta(cedula, fecha)

        def acumular(filas, reg):
            dia = reg.calcular_total_dia()
            anterior = filas[-1][2] if filas else 0.0

            return filas + [(reg.fecha, dia, round(anterior + dia, 2))]

        return reduce(acumular, registros, [])

    def calorias_por_tipo_comida(self, cedula, fecha):
        registros = self.registros_hasta(cedula, fecha)
        todos_detalles = reduce(lambda acum, reg: acum + reg.detalles, registros, [])

        def sumar_tipo(acum, detalle):
            tipo = detalle.tipo_comida
            acum[tipo] = round(acum.get(tipo, 0.0) + detalle.calcular_subtotal_calorias(), 2)

            return acum

        return reduce(sumar_tipo, todos_detalles, {})

    def evaluar_cumplimiento_general(self):
        return list(map(self.evaluar_persona, self.listar_personas()))

    @staticmethod
    def evaluar_persona(persona):
        objetivo = persona.objetivo
        peso = persona.obtener_ultimo_peso()
        totales = list(map(lambda reg: reg.calcular_total_dia(), persona.registros))
        dias_en_meta = len(list(filter(objetivo.calorias_en_meta, totales))) if objetivo else 0
        promedio = reduce(lambda acum, total: acum + total, totales, 0.0) / len(totales) if totales else 0.0

        if objetivo is None: estado = "Sin objetivo"
        elif peso is None: estado = "Sin evaluación"
        elif objetivo.esta_cumplido(peso): estado = "Objetivo cumplido"
        else: estado = "En progreso"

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

        if persona is None: return []

        return [self.evaluar_persona(persona)]