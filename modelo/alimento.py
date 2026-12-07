from abc import ABC, abstractmethod

class Alimento(ABC):
    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas):
        self.codigo = codigo
        self.nombre = nombre
        self.calorias = calorias
        self.proteinas = proteinas
        self.carbohidratos = carbohidratos
        self.grasas = grasas

    @abstractmethod
    def obtener_tipo(self):
        pass #Devuelve si es comida sólida o bebida

    @abstractmethod
    def obtener_cantidad(self):
        pass #Devuelve la cantidad de un tipo, por ejemplo 150 gramos