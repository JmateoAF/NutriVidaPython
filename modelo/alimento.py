from abc import ABC, abstractmethod

class Alimento(ABC):
    TIPOS = ["Comida sólida", "Bebida"]

    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas):
        self.codigo = codigo
        self.nombre = nombre
        self.calorias = calorias
        self.proteinas = proteinas
        self.carbohidratos = carbohidratos
        self.grasas = grasas

    @staticmethod
    def validar_codigo(codigo):
        return codigo.isalnum()

    @abstractmethod
    def obtener_tipo(self):
        pass

    @abstractmethod
    def obtener_cantidad(self):
        pass

    @abstractmethod
    def obtener_valor_cantidad(self):
        pass

    @abstractmethod
    def establecer_cantidad(self, valor):
        pass

    def etiqueta(self):
        return f"{self.codigo} - {self.nombre} ({self.obtener_cantidad()}, {self.calorias:g} kcal)"
