from abc import ABC, abstractmethod


class Usuario(ABC):
    def __init__(self, usuario, nombre, contrasena):
        self.usuario = usuario
        self.nombre = nombre
        self.__contrasena = contrasena

    def verificar_contrasena(self, contrasena):
        return self.__contrasena == contrasena

    def cambiar_contrasena(self, nueva_contrasena):
        self.__contrasena = nueva_contrasena

    @abstractmethod
    def obtener_rol(self):
        pass