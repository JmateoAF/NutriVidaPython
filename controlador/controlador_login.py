from controlador.controlador_principal_admin import ControladorPrincipalAdmin
from controlador.controlador_principal_usuario import ControladorPrincipalUsuario
from modelo.persona import Persona
from vista.vista_principal_admin import VistaPrincipalAdmin
from vista.vista_principal_usuario import VistaPrincipalUsuario

class ControladorLogin:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista

        self.vista_principal = None
        self.controlador_principal = None

        self.vista.cmbSexoReg.addItems(Persona.SEXOS)

        self.vista.btnIngresar.clicked.connect(self.ingresar)
        self.vista.txtContrasena.returnPressed.connect(self.ingresar)
        self.vista.btnSalir.clicked.connect(self.vista.close)
        self.vista.btnRegistrar.clicked.connect(self.registrar)
        self.vista.btnLimpiarReg.clicked.connect(self.limpiar_registro)

    def iniciar(self):
        self.vista.show()

    def ingresar(self):
        if not self.vista.login_completo(): return None

        cuenta = self.modelo.iniciar_sesion(self.vista.txtUsuario.text().strip(), self.vista.txtContrasena.text())

        if cuenta is None: return self.vista.advertir("Usuario o contraseña incorrectos.", self.vista.txtContrasena)

        self.limpiar_login()

        if cuenta.obtener_rol() == "Administrador":
            self.vista_principal = VistaPrincipalAdmin()
            self.controlador_principal = ControladorPrincipalAdmin(self.modelo, self.vista_principal, cuenta, self.volver_al_login)
        else:
            self.vista_principal = VistaPrincipalUsuario()
            self.controlador_principal = ControladorPrincipalUsuario(self.modelo, self.vista_principal, cuenta, self.volver_al_login)

        self.controlador_principal.iniciar()
        self.vista.hide()

        return None

    def volver_al_login(self):
        self.mostrar_pestana_login()
        self.vista.show()

        self.vista_principal.close()
        self.vista_principal = None
        self.controlador_principal = None

    def registrar(self):
        if not self.vista.registro_completo(): return None

        cedula = self.vista.txtCedulaReg.text().strip()
        nombre = " ".join(self.vista.txtNombreReg.text().split())
        contrasena = self.vista.txtContrasenaReg.text()

        if not Persona.validar_cedula(cedula): return self.vista.advertir("La cédula ingresada no es válida.", self.vista.txtCedulaReg)
        if not Persona.validar_nombre(nombre): return self.vista.advertir("El nombre solo debe contener letras.", self.vista.txtNombreReg)
        if not Persona.validar_contrasena(contrasena): return self.vista.advertir("La contraseña debe tener al menos 4 caracteres.", self.vista.txtContrasenaReg)
        if contrasena != self.vista.txtConfirmarContrasena.text(): return self.vista.advertir("Las contraseñas no coinciden.", self.vista.txtConfirmarContrasena)
        if self.modelo.buscar_persona(cedula): return self.vista.advertir("Ya existe una cuenta registrada con esa cédula.", self.vista.txtCedulaReg)

        persona = Persona(cedula, nombre, self.vista.spnEdadReg.value(), self.vista.dspnEstaturaReg.value(), self.vista.cmbSexoReg.currentText(), contrasena)

        if self.modelo.agregar_persona(persona):
            self.vista.informar("Cuenta creada", "Registro exitoso. Ahora puede iniciar sesión con su cédula y contraseña.")
            self.limpiar_registro()
            self.mostrar_pestana_login(cedula)
        else: self.vista.critico("Error", "No fue posible guardar la información.")

        return None

    def limpiar_login(self):
        self.vista.txtUsuario.clear()
        self.vista.txtContrasena.clear()
        self.vista.txtUsuario.setFocus()

    def limpiar_registro(self):
        self.vista.txtCedulaReg.clear()
        self.vista.txtNombreReg.clear()
        self.vista.spnEdadReg.setValue(20)
        self.vista.dspnEstaturaReg.setValue(1.70)
        self.vista.cmbSexoReg.setCurrentIndex(0)
        self.vista.txtContrasenaReg.clear()
        self.vista.txtConfirmarContrasena.clear()
        self.vista.txtCedulaReg.setFocus()

    def mostrar_pestana_login(self, usuario=""):
        self.vista.tabLogin.setCurrentIndex(0)
        self.vista.txtUsuario.setText(usuario)
        self.vista.txtContrasena.clear()

        if usuario: self.vista.txtContrasena.setFocus()
        else: self.vista.txtUsuario.setFocus()
