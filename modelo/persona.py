from functools import reduce

from modelo.evaluacion_seguimiento import EvaluacionSeguimiento

class Persona:
    SEXOS = ["Masculino", "Femenino"]

    def __init__(self, cedula, nombre, edad, estatura, sexo):
        self.cedula = cedula
        self.nombre = nombre
        self.edad = edad
        self.estatura = estatura  # en metros
        self.sexo = sexo
        self.objetivo = None  # El objetivo nutricional de la persona
        self.evaluaciones = []  # Historial de seguimiento (peso, IMC, observaciones)
        self.registros = []  # Registros diarios de lo que comió la persona día tras día

    @staticmethod
    def validar_cedula(cedula):
        """Cédula ecuatoriana: 10 dígitos, provincia 01-24 o 30, tercer dígito < 6 y dígito verificador módulo 10."""
        if len(cedula) != 10 or not cedula.isdecimal():
            return False
        if cedula[0:2] not in [f"{provincia:02d}" for provincia in range(1, 25)] + ["30"] or cedula[2] > "5":
            return False
        productos = map(lambda digito, coeficiente: int(digito) * coeficiente, cedula[:9], [2, 1, 2, 1, 2, 1, 2, 1, 2])
        suma = reduce(lambda acum, producto: acum + (producto - 9 if producto > 9 else producto), productos, 0)
        return int(cedula[9]) == (10 - suma % 10) % 10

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

    # Calcula el índice de masa corporal; si no se indica el peso usa el último peso registrado
    def calcular_imc_actual(self, peso_actual=None):
        if peso_actual is None:
            peso_actual = self.obtener_ultimo_peso()
        if peso_actual is None:
            return None
        try:
            # la fórmula real del imc: peso(kilos) / (estatura(metros) ** 2) - Redondeo a 2 decimales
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
        """Se usa cuando cambia la estatura, para que el historial siga siendo coherente."""
        for evaluacion in self.evaluaciones:
            evaluacion.imc_calculado = self.calcular_imc_actual(evaluacion.peso_registrado)

    def buscar_evaluacion(self, fecha):
        return next(filter(lambda evaluacion: evaluacion.fecha_registro == fecha, self.evaluaciones), None)

    def obtener_ultima_evaluacion(self):
        if not self.evaluaciones:
            return None
        # max recorre las evaluaciones y se queda con la de fecha más reciente
        return max(self.evaluaciones, key=lambda evaluacion: evaluacion.fecha_registro)

    def obtener_ultimo_peso(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.peso_registrado if ultima else None

    def obtener_imc_actual(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.imc_calculado if ultima else None

    def obtener_categoria_imc(self):
        return Persona.clasificar_imc(self.obtener_imc_actual())

    def buscar_registro(self, fecha):
        return next(filter(lambda registro: registro.fecha == fecha, self.registros), None)

    def agregar_registro(self, registro):
        self.registros.append(registro)
