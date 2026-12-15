from functools import reduce

from modelo.evaluacion_seguimiento import EvaluacionSeguimiento
from modelo.usuario import Usuario

class Persona(Usuario):
    SEXOS = ["Masculino", "Femenino"]

    def __init__(self, cedula, nombre, edad, estatura, sexo, contrasena="1234"):
        super().__init__(cedula, nombre, contrasena)
        self.cedula = cedula
        self.edad = edad
        self.estatura = estatura
        self.sexo = sexo
        self.objetivo = None
        self.evaluaciones = []
        self.registros = []

    def obtener_rol(self):
        return "Usuario"

    @staticmethod
    def validar_cedula(cedula):
        if len(cedula) != 10 or not cedula.isdecimal():
            return False
        provincia = int(cedula[0:2])
        if not (1 <= provincia <= 24 or provincia == 30) or int(cedula[2]) > 5:
            return False
        coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
        productos = map(lambda digito, coef: int(digito) * coef, cedula[:9], coeficientes)
        suma = reduce(lambda acum, prod: acum + (prod - 9 if prod > 9 else prod), productos, 0)
        return int(cedula[9]) == (10 - suma % 10) % 10

    @staticmethod
    def validar_nombre(nombre):
        for caracter in nombre:
            if not (caracter.isalpha() or caracter == " "):
                return False
        return True

    @staticmethod
    def validar_contrasena(contrasena):
        return len(contrasena) >= 4

    @staticmethod
    def clasificar_imc(imc):
        if imc is None:
            return "Sin evaluación"
        if imc < 18.5:
            return "Bajo peso"
        if imc < 25:
            return "Normal"
        if imc < 30:
            return "Sobrepeso"
        return "Obesidad"

    def calcular_imc_actual(self, peso_actual=None):
        if peso_actual is None:
            peso_actual = self.obtener_ultimo_peso()
        if peso_actual is None:
            return None
        try:
            return round(peso_actual / (self.estatura ** 2), 2)
        except ZeroDivisionError:
            return 0.0

    def establecer_objetivo(self, objetivo):
        self.objetivo = objetivo

    def agregar_evaluacion(self, fecha, peso, observaciones):
        imc = self.calcular_imc_actual(peso)
        evaluacion = EvaluacionSeguimiento(fecha, peso, imc, observaciones)
        self.evaluaciones.append(evaluacion)
        return evaluacion

    def recalcular_imc_evaluaciones(self):
        for evaluacion in self.evaluaciones:
            evaluacion.imc_calculado = self.calcular_imc_actual(evaluacion.peso_registrado)

    def buscar_evaluacion(self, fecha):
        encontradas = list(filter(lambda evl: evl.fecha_registro == fecha, self.evaluaciones))
        return encontradas[0] if encontradas else None

    def obtener_ultima_evaluacion(self):
        if not self.evaluaciones:
            return None
        return max(self.evaluaciones, key=lambda evl: evl.fecha_registro)

    def obtener_ultimo_peso(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.peso_registrado if ultima else None

    def obtener_imc_actual(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.imc_calculado if ultima else None

    def obtener_categoria_imc(self):
        return Persona.clasificar_imc(self.obtener_imc_actual())

    def buscar_registro(self, fecha):
        encontrados = list(filter(lambda reg: reg.fecha == fecha, self.registros))
        return encontrados[0] if encontrados else None

    def agregar_registro(self, registro):
        self.registros.append(registro)