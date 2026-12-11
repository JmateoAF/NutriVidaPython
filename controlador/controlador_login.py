from controlador.controlador_base import ControladorBase
from controlador.controlador_principal_admin import ControladorPrincipalAdmin
from controlador.controlador_principal_usuario import ControladorPrincipalUsuario
from modelo.errores import ErrorValidacion
from modelo.persona import Persona
from vista.vista_principal_admin import VistaPrincipalAdmin
from vista.vista_principal_usuario import VistaPrincipalUsuario


class ControladorLogin(ControladorBase):
    def __init__(self, modelo, vista):
        super().__init__(modelo, vista)
        self.vista_principal = None
        self.controlador_principal = None

        self.vista.btnIngresar.clicked.connect(self.ingresar)
        self.vista.txtContrasena.returnPressed.connect(self.ingresar)
        self.vista.btnRegistrar.clicked.connect(self.registrar)
        self.vista.btnLimpiarReg.clicked.connect(self.vista.limpiar_registro)

    def iniciar(self):
        self.vista.show()

    def ingresar(self):
        datos = self.vista.capturar_login()
        if not datos["usuario"]:
            self.vista.advertir("Debe ingresar su usuario o cédula.", "txtUsuario")
            return
        if not datos["contrasena"]:
            self.vista.advertir("Debe ingresar su contraseña.", "txtContrasena")
            return

        cuenta = self.modelo.iniciar_sesion(datos["usuario"], datos["contrasena"])
        if cuenta is None:
            self.vista.advertir("Usuario o contraseña incorrectos.", "txtContrasena")
            return

        self.vista.limpiar_login()

        if cuenta.obtener_rol() == "Administrador":
            self.vista_principal = VistaPrincipalAdmin(cuenta)
            self.controlador_principal = ControladorPrincipalAdmin(
                self.modelo, self.vista_principal, cuenta, self.volver_al_login
            )
        else:
            self.vista_principal = VistaPrincipalUsuario(cuenta)
            self.controlador_principal = ControladorPrincipalUsuario(
                self.modelo, self.vista_principal, cuenta, self.volver_al_login
            )

        self.controlador_principal.iniciar()
        self.vista.hide()

    def volver_al_login(self):
        # Mostrar primero el login antes de cerrar la ventana principal para que Qt no cierre la app
        self.vista.mostrar_pestana_login()
        self.vista.show()
        if self.vista_principal is not None:
            self.vista_principal.close()
            self.vista_principal = None
            self.controlador_principal = None

    def registrar(self):
        datos = self.vista.capturar_registro()
        try:
            cedula = datos["cedula"]
            if not cedula:
                raise ErrorValidacion("Debe ingresar la cédula.", "txtCedulaReg")
            if not Persona.validar_cedula(cedula):
                raise ErrorValidacion("La cédula ingresada no es válida.", "txtCedulaReg")
            nombre = " ".join(datos["nombre"].split())
            if not nombre:
                raise ErrorValidacion("Debe ingresar el nombre.", "txtNombreReg")
            for caracter in nombre:
                if not (caracter.isalpha() or caracter == " "):
                    raise ErrorValidacion("El nombre solo debe contener letras.", "txtNombreReg")
            if not datos["sexo"]:
                raise ErrorValidacion("Debe seleccionar el sexo.", "cmbSexoReg")
            if len(datos["contrasena"]) < 4:
                raise ErrorValidacion("La contraseña debe tener al menos 4 caracteres.", "txtContrasenaReg")
            if datos["contrasena"] != datos["confirmar"]:
                raise ErrorValidacion("Las contraseñas no coinciden.", "txtConfirmarContrasena")

            persona = Persona(
                cedula, nombre, datos["edad"], datos["estatura"],
                datos["sexo"], datos["contrasena"]
            )
            if not self.modelo.agregar_persona(persona):
                raise ErrorValidacion("Ya existe una cuenta registrada con esa cédula.", "txtCedulaReg")
        except ErrorValidacion as error:
            self.vista.advertir(str(error), error.campo)
            return

        if self.guardar_datos():
            self.vista.informar(
                "Cuenta creada",
                "Registro exitoso. Ahora puede iniciar sesión con su cédula y contraseña."
            )
            self.vista.limpiar_registro()
            self.vista.mostrar_pestana_login(cedula)
