import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

class AppGeneradorPDF(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        
        # Inicialización del soporte Drag and Drop
        self.TkdndVersion = TkinterDnD._require(self)
        
        self.title("Generador Veterquimica - Recepción/Despacho")
        self.geometry("600x850")
        ctk.set_appearance_mode("dark")
        
        self.rutas_imagenes = []

        # Título
        ctk.CTkLabel(self, text="Registro de Movimiento", font=("Arial", 22, "bold")).pack(pady=15)

        # Recepción o Despacho
        self.modo_var = ctk.StringVar(value="Recepción")
        ctk.CTkSegmentedButton(self, values=["Recepción", "Despacho"], variable=self.modo_var).pack(pady=5)

        # Formulario con Scroll
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=540, height=450)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        self.entradas = {}
        # Datos basados en la Guía 869873 [cite: 3-13]
        campos = [
            ("Empresa", "Veterquimica"), ("Fecha", "05-01-2026"), ("Guía", "869873"), 
            ("Ref", "4500150703"), ("Sku", "100225-Fosfato Dicalcico"), ("Lote", "LFB051225"), 
            ("Contenedor", "TRHU2982251"), ("Fecha Elaboración", "05-12-2025"), 
            ("Fecha Vencimiento", "05-12-2027"), ("Cantidad", "25 pallet x 1000"), 
            ("Chofer", "Andres Debarca"), ("Patente", "GXXW-33"), ("Rampla", "KDGG-76")
        ]

        for campo, placeholder in campos:
            f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"{campo}:", width=140, anchor="w").pack(side="left", padx=5)
            entry = ctk.CTkEntry(f, placeholder_text=placeholder, width=320)
            entry.pack(side="right", padx=5, fill="x", expand=True)
            self.entradas[campo] = entry

        # Área de Arrastre Corregida (Usando Frame para el borde)
        self.drop_container = ctk.CTkFrame(
            self, height=120, fg_color="#2b2b2b", corner_radius=10,
            border_width=2, border_color="#1f6aa5"
        )
        self.drop_container.pack(pady=15, padx=30, fill="x")
        self.drop_container.pack_propagate(False) # Evita que el frame se encoja

        self.drop_label = ctk.CTkLabel(
            self.drop_container, text="Arrastra las fotos aquí\n(JPEG / PNG)",
            font=("Arial", 12)
        )
        self.drop_label.pack(expand=True)
        
        # Registro de eventos en el contenedor
        self.drop_container.drop_target_register(DND_FILES)
        self.drop_container.dnd_bind('<<Drop>>', self.procesar_archivos)

        # Botón Generar
        ctk.CTkButton(
            self, text="Generar PDF Final", height=45,
            command=self.crear_pdf, fg_color="#1f6aa5", font=("Arial", 14, "bold")
        ).pack(pady=20)

    def procesar_archivos(self, event):
        archivos = self.splitlist(event.data)
        for f in archivos:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                self.rutas_imagenes.append(f)
        self.drop_label.configure(text=f"{len(self.rutas_imagenes)} imágenes cargadas", text_color="#5ec962")

    def crear_pdf(self):
        tipo = self.modo_var.get()
        guia = self.entradas["Guía"].get()
        nombre_pdf = f"Informe_{tipo}_{guia}.pdf"
        
        c = canvas.Canvas(nombre_pdf, pagesize=letter)
        ancho, alto = letter

        # Datos de la Guía [cite: 1-13]
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, alto - 50, f"{tipo} - {self.entradas['Empresa'].get()}")
        
        c.setFont("Helvetica", 11)
        y = alto - 90
        for campo, entry in self.entradas.items():
            c.drawString(50, y, f"{campo}: {entry.get()}")
            y -= 20

        c.showPage()

        # Imágenes (Cero o más fotos) [cite: 14-38]
        for ruta in self.rutas_imagenes:
            try:
                c.drawImage(ruta, 50, 50, width=ancho-100, height=alto-100, preserveAspectRatio=True)
                c.showPage()
            except:
                pass

        c.save()
        self.drop_label.configure(text="¡PDF Creado con éxito!", text_color="#1f6aa5")
        self.rutas_imagenes = []

if __name__ == "__main__":
    app = AppGeneradorPDF()
    app.mainloop()