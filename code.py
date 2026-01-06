import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from tkinter import messagebox
import os
import sys
def resource_path(relative_path):
    """ Obtiene la ruta absoluta para recursos, compatible con PyInstaller """
    try:
        # PyInstaller crea una carpeta temporal y guarda la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class AppGeneradorPDF(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        
        self.TkdndVersion = TkinterDnD._require(self)
        self.title("Generador - Recepción/Despacho")
        self.geometry("600x900")
        
        # --- CARGA DE ICONO CORREGIDA ---
        icon_res = resource_path("icono.ico")
        if os.path.exists(icon_res):
            try:
                self.iconbitmap(icon_res)
            except Exception as e:
                print(f"Error cargando icono: {e}")
        else:
            print("El archivo icono.ico no se encontró en la ruta de recursos.")
        # --------------------------------

        ctk.set_appearance_mode("dark")
        
        self.rutas_imagenes = []
        self.entradas_adicionales = [] 

        # Título
        ctk.CTkLabel(self, text="Registro de Movimiento", font=("Arial", 22, "bold")).pack(pady=15)

        # Recepción o Despacho
        self.modo_var = ctk.StringVar(value="Recepción")
        ctk.CTkSegmentedButton(self, values=["Recepción", "Despacho"], variable=self.modo_var).pack(pady=5)

        # Formulario con Scroll
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=540, height=500)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        self.entradas = {}
        campos = [
            ("Empresa", "Veterquimica"), ("Fecha", "05-01-2026"), ("Guía", "869873"), 
            ("Ref", "4500150703"), ("Sku", "100225-Fosfato Dicalcico"), ("Lote", "LFB051225"), 
            ("Fecha Elaboración", "05-12-2025"), ("Fecha Vencimiento", "05-12-2027"), 
            ("Cantidad", "25 pallet x 1000"), ("Contenedor", "TRHU2982251"), 
            ("Chofer", "Andres Debarca"), ("Patente", "GXXW-33"), ("Rampla", "KDGG-76")
        ]

        for campo, placeholder in campos:
            f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"{campo}:", width=140, anchor="w").pack(side="left", padx=5)
            entry = ctk.CTkEntry(f, placeholder_text=placeholder, width=320)
            entry.pack(side="right", padx=5, fill="x", expand=True)
            self.entradas[campo] = entry

        # Sección de Campos Adicionales
        self.label_extra = ctk.CTkLabel(self.scroll_frame, text="Campos Adicionales", font=("Arial", 14, "bold"))
        self.label_extra.pack(pady=(15, 5))
        
        self.btn_add_field = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Campo Personalizado", 
            command=self.agregar_fila_adicional, fg_color="#28a745", hover_color="#218838"
        )
        self.btn_add_field.pack(pady=5)

        # Área de Arrastre
        self.drop_container = ctk.CTkFrame(
            self, height=80, fg_color="#2b2b2b", corner_radius=10,
            border_width=2, border_color="#1f6aa5"
        )
        self.drop_container.pack(pady=10, padx=30, fill="x")
        self.drop_container.pack_propagate(False)

        self.drop_label = ctk.CTkLabel(
            self.drop_container, text="Arrastra las fotos aquí",
            font=("Arial", 12)
        )
        self.drop_label.pack(expand=True)
        
        self.drop_container.drop_target_register(DND_FILES)
        self.drop_container.dnd_bind('<<Drop>>', self.procesar_archivos)

        # Botón Generar
        ctk.CTkButton(
            self, text="Generar PDF Final", height=45,
            command=self.crear_pdf, fg_color="#1f6aa5", font=("Arial", 14, "bold")
        ).pack(pady=15)

    def agregar_fila_adicional(self):
        f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        f.pack(fill="x", pady=2)
        e_nombre = ctk.CTkEntry(f, placeholder_text="Nombre (Ej: Lugar)", width=140)
        e_nombre.pack(side="left", padx=5)
        e_valor = ctk.CTkEntry(f, placeholder_text="Valor (Ej: Bucalemu 5681)", width=320)
        e_valor.pack(side="right", padx=5, fill="x", expand=True)
        self.entradas_adicionales.append((e_nombre, e_valor))

    def procesar_archivos(self, event):
        archivos = self.splitlist(event.data)
        for f in archivos:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                if f not in self.rutas_imagenes:
                    self.rutas_imagenes.append(f)
        self.drop_label.configure(text=f"{len(self.rutas_imagenes)} imágenes cargadas", text_color="#5ec962")

    def crear_pdf(self):
        # Validaciones Obligatorias
        obligatorios = ["Empresa", "Fecha", "Guía"]
        for campo in obligatorios:
            if not self.entradas[campo].get().strip():
                messagebox.showwarning("Atención", f"El campo '{campo}' es obligatorio para generar el PDF.")
                return

        tipo = self.modo_var.get()
        empresa = self.entradas["Empresa"].get().strip()
        guia = self.entradas["Guía"].get().strip()
        
        # --- CAMBIO AQUÍ: Nuevo formato de nombre de archivo ---
        nombre_pdf = f"Archivo {tipo} {empresa} - {guia}.pdf"
        
        c = canvas.Canvas(nombre_pdf, pagesize=letter)
        ancho, alto = letter

        # Cabecera
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, alto - 50, f"{tipo} - {empresa}")
        
        c.setFont("Helvetica", 11)
        y = alto - 90

        # Imprimir campos base (Solo si tienen contenido)
        for campo, entry in self.entradas.items():
            valor = entry.get().strip()
            if valor:
                c.drawString(50, y, f"{campo}: {valor}")
                y -= 20
        
        # Imprimir campos adicionales dinámicos
        for e_nom, e_val in self.entradas_adicionales:
            nom = e_nom.get().strip()
            val = e_val.get().strip()
            if nom and val:
                c.drawString(50, y, f"{nom}: {val}")
                y -= 20

        c.showPage()

        # Imágenes (Una por página)
        for ruta in self.rutas_imagenes:
            try:
                c.drawImage(ruta, 50, 50, width=ancho-100, height=alto-100, preserveAspectRatio=True, anchor='c')
                c.showPage()
            except Exception as e:
                print(f"Error al cargar imagen {ruta}: {e}")

        c.save()
        messagebox.showinfo("Éxito", f"PDF generado: {nombre_pdf}")
        self.drop_label.configure(text="Arrastra las fotos aquí", text_color="white")
        self.rutas_imagenes = []

if __name__ == "__main__":
    app = AppGeneradorPDF()
    app.mainloop()