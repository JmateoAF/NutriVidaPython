from modelo.alimento import Alimento
from modelo.bebida import Bebida
from src.guis.frm_alimento import Ui_frmAlimento
from vista.vista_base import VistaBase

class VistaAlimento(VistaBase, Ui_frmAlimento):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.cmbTipo.addItems(Alimento.TIPOS)
        self.configurar_tabla(self.tblAlimentos, ["Código", "Nombre", "Tipo", "Cantidad", "Calorías", "Proteínas", "Carbohidratos", "Grasas"], True)
        self.ajustar_tipo()
        self.cmbTipo.currentIndexChanged.connect(self.ajustar_tipo)

    def ajustar_tipo(self):
        """Gramos para comida sólida, mililitros para bebida (y solo las bebidas pueden ser alcohólicas)."""
        es_bebida = self.cmbTipo.currentText() == "Bebida"
        self.lblCantidad.setText("Mililitros:" if es_bebida else "Gramos:")
        self.chkEsAlcoholica.setEnabled(es_bebida)
        if not es_bebida:
            self.chkEsAlcoholica.setChecked(False)

    def capturar_datos(self):
        return {
            "codigo": self.txtCodigo.text().strip().upper(),
            "nombre": self.txtNombre.text().strip(),
            "tipo": self.cmbTipo.currentText() if self.cmbTipo.currentIndex() > 0 else "",
            "cantidad": self.dspnCantidad.value(),
            "calorias": self.dspnCalorias.value(),
            "proteinas": self.dspnProteinas.value(),
            "carbohidratos": self.dspnCarbohidratos.value(),
            "grasas": self.dspnGrasas.value(),
            "es_alcoholica": self.chkEsAlcoholica.isChecked(),
        }

    def mostrar_alimento(self, alimento):
        self.txtCodigo.setText(alimento.codigo)
        self.txtNombre.setText(alimento.nombre)
        self.cmbTipo.setCurrentText(alimento.obtener_tipo())
        self.dspnCantidad.setValue(alimento.obtener_valor_cantidad())
        self.dspnCalorias.setValue(alimento.calorias)
        self.dspnProteinas.setValue(alimento.proteinas)
        self.dspnCarbohidratos.setValue(alimento.carbohidratos)
        self.dspnGrasas.setValue(alimento.grasas)
        self.chkEsAlcoholica.setChecked(isinstance(alimento, Bebida) and alimento.es_alcoholica)

    def limpiar(self):
        self.txtCodigo.clear()
        self.txtNombre.clear()
        self.cmbTipo.setCurrentIndex(0)
        self.chkEsAlcoholica.setChecked(False)
        self.ajustar_tipo()
        for campo in (self.dspnCalorias, self.dspnProteinas, self.dspnCarbohidratos, self.dspnGrasas):
            campo.setValue(0)
        self.dspnCantidad.setValue(100)
        self.txtBuscar.clear()
        self.tblAlimentos.clearSelection()
        self.modo_edicion(False)
        self.txtCodigo.setFocus()

    def modo_edicion(self, editando):
        """Editando: el código y el tipo no se pueden cambiar (el alimento ya forma parte del catálogo)."""
        self.txtCodigo.setReadOnly(editando)
        self.cmbTipo.setEnabled(not editando)
        self.btnGuardar.setEnabled(not editando)
        self.btnModificar.setEnabled(editando)
        self.btnEliminar.setEnabled(editando)

    def codigo_seleccionado(self):
        filas = self.tblAlimentos.selectionModel().selectedRows()
        return self.tblAlimentos.item(filas[0].row(), 0).text() if filas else None

    def cargar_tabla(self, alimentos):
        filas = []
        for a in alimentos:
            tipo = a.obtener_tipo()
            if isinstance(a, Bebida) and a.es_alcoholica:
                tipo = tipo + " (alcohólica)"
            filas.append((
                a.codigo, a.nombre, tipo,
                a.obtener_cantidad(), a.calorias, a.proteinas, a.carbohidratos, a.grasas
            ))
        self.llenar_tabla(self.tblAlimentos, filas)
