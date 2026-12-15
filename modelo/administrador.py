from modelo.usuario import Usuario

class Administrador(Usuario):
    def __init__(self, usuario, nombre, contrasena, cargo = "Administrador"):
        super().__init__(usuario, nombre, contrasena)
        self.cargo = cargo

    def obtener_rol(self):
        return "Administrador"
