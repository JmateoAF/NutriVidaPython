from modelo.evaluacion_seguimiento import EvaluacionSeguimiento

class Persona:
    def __init__(self, cedula, nombre, edad, estatura, sexo):
        self.cedula = cedula
        self.nombre = nombre
        self.edad = edad
        self.estatura = estatura
        self.sexo = sexo
        self.objetivo = None #El objetivo nutricional de la persona
        self.evaluaciones = [] #Lista de todo el historia de seguimiento imc, observaciones
        self.registros = [] #Lista de los registros diarios de que comio el usuario dia tras dia

    #Metodo para calcular el índice de masa corporal según el último peso registado
    def calcular_imc_actual(self, peso_actual):
        try:
            #la fórmula real del imc: peso(kilos) / (estatura(metros) ** 2) - Redondeo a 2 decimales
            return round(peso_actual / (self.estatura ** 2), 2)
        except ZeroDivisionError:
            return 0.0

    def agregar_evaluacion(self, fecha, peso, observaciones):
        imc = self.calcular_imc_actual(peso)
        evaluacion = EvaluacionSeguimiento(fecha, peso, imc, observaciones)
        self.evaluaciones.append(evaluacion)
        return evaluacion

    def obtener_ultima_evaluacion(self):
        if not self.evaluaciones:
            return None
        #Recorre la lista de evaluaciones, cada objeto se lo pasa al key y guarda la fecha obtenida de cada object
        #Con cada fecha obtenida, max saca la fecha más alta
        return max(self.evaluaciones, key = lambda evl: evl.fecha_registro)

    def obtener_ultimo_peso(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.peso_registrado if ultima else None

    def obtener_imc_actual(self):
        ultima = self.obtener_ultima_evaluacion()
        return ultima.imc_calculado if ultima else None

    def obtener_categoria_imc(self):
        imc = self.obtener_imc_actual()
        if imc is None:
            return "Sin evaluación"
        elif imc < 18.5:
            return "Bajo peso"
        elif imc < 25:
            return "Normal"
        elif imc < 30:
            return "Sobrepeso"
        return "Obesidad"

    def buscar_registro(self, fecha):
        return next(filter(lambda rgs: rgs.fecha == fecha, self.registros), None)

    def agregar_registro(self, registro):
        self.registros.append(registro)