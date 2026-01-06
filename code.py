import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Frame
from reportlab.lib.enums import TA_JUSTIFY
from tkinter import messagebox
import os
import sys

def resource_path(relative_path):
    """ Obtiene la ruta absoluta para recursos, compatible con PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class AppGeneradorPDF(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        
        self.TkdndVersion = TkinterDnD._require(self)
        self.title("Generador - Recepción/Despacho")
        
        # Ajuste responsivo (85% del alto de pantalla)
        ancho_app = 650
        alto_pantalla = self.winfo_screenheight()
        alto_app = int(alto_pantalla * 0.85) 
        self.geometry(f"{ancho_app}x{alto_app}")

        # --- CONFIGURACIÓN DEL ICONO ---
        # iconbitmap establece el icono de la ventana y de la barra de tareas en Windows
        icon_res = resource_path("icono.ico")
        if os.path.exists(icon_res):
            try:
                self.iconbitmap(icon_res)
            except Exception as e:
                print(f"No se pudo cargar el icono en la esquina: {e}")
            
        ctk.set_appearance_mode("dark")
        self.rutas_imagenes = []
        self.entradas_adicionales = [] 
        self.productos_widgets = [] 

        # 1. Título y Selector
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(self.header_frame, text="Registro de Movimiento", font=("Arial", 22, "bold")).pack(pady=10)
        self.modo_var = ctk.StringVar(value="Recepción")
        ctk.CTkSegmentedButton(self.header_frame, values=["Recepción", "Despacho"], variable=self.modo_var).pack(pady=5)

        # 2. Formulario con Scroll
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=600)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # --- CAMPOS ACTUALIZADOS (Cantidad Total y Chofer) ---
        self.entradas = {}
        campos_base = [
            ("Empresa", "Veterquimica"), 
            ("Fecha", "06-01-2026"), 
            ("Guía", "869873"), 
            ("Ref", "4500150703"), 
            ("Cantidad Total", "25 pallet x 1000 Kg"), # Ajuste solicitado
            ("Contenedor", "TRHU2982251"), 
            ("Chofer", "Roberto Alarcón"),          # Ajuste solicitado
            ("Patente", "GXXW-33"), 
            ("Rampla", "KDGG-76")
        ]

        for campo, placeholder in campos_base:
            f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"{campo}:", width=140, anchor="w").pack(side="left", padx=5)
            entry = ctk.CTkEntry(f, placeholder_text=placeholder)
            entry.pack(side="right", padx=5, fill="x", expand=True)
            self.entradas[campo] = entry

        # --- SECCIÓN DINÁMICA DE PRODUCTOS ---
        ctk.CTkLabel(self.scroll_frame, text="Detalle de Productos", font=("Arial", 16, "bold"), text_color="#1f6aa5").pack(pady=(20, 10))
        
        self.container_productos = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.container_productos.pack(fill="x")
        
        self.btn_add_prod = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Producto", 
            command=self.agregar_producto_ui, fg_color="#1f6aa5", hover_color="#154c7a"
        )
        self.btn_add_prod.pack(pady=10)
        
        self.agregar_producto_ui()

        # Sección de Campos Adicionales
        ctk.CTkLabel(self.scroll_frame, text="Otros Datos / Observaciones", font=("Arial", 14, "bold")).pack(pady=(20, 5))
        self.btn_add_field = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Campo Personalizado", 
            command=self.agregar_fila_adicional, fg_color="#28a745", hover_color="#218838"
        )
        self.btn_add_field.pack(pady=5)

        # 3. Acciones Finales (Footer)
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.pack(fill="x", side="bottom", pady=10)

        self.drop_container = ctk.CTkFrame(self.footer_frame, height=60, fg_color="#2b2b2b", corner_radius=10, border_width=2, border_color="#1f6aa5")
        self.drop_container.pack(pady=5, padx=30, fill="x")
        self.drop_container.pack_propagate(False)

        self.drop_label = ctk.CTkLabel(self.drop_container, text="Arrastra las fotos aquí")
        self.drop_label.pack(expand=True)
        self.drop_container.drop_target_register(DND_FILES)
        self.drop_container.dnd_bind('<<Drop>>', self.procesar_archivos)

        ctk.CTkButton(self.footer_frame, text="Generar PDF Final", height=45, command=self.crear_pdf, fg_color="#1f6aa5", font=("Arial", 14, "bold")).pack(pady=10, padx=30, fill="x")

    def agregar_producto_ui(self):
        frame_prod = ctk.CTkFrame(self.container_productos, border_width=1, border_color="#444")
        frame_prod.pack(fill="x", pady=5, padx=5)
        
        f1 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f1.pack(fill="x", padx=5, pady=2)
        
        sku = ctk.CTkEntry(f1, placeholder_text="SKU", width=250)
        sku.pack(side="left", padx=2, fill="x", expand=True)
        lote = ctk.CTkEntry(f1, placeholder_text="Lote", width=150)
        lote.pack(side="left", padx=2, fill="x", expand=True)
        
        f2 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f2.pack(fill="x", padx=5, pady=2)
        
        f_elab = ctk.CTkEntry(f2, placeholder_text="Fecha Elab (DD-MM-AAAA)")
        f_elab.pack(side="left", padx=2, fill="x", expand=True)
        f_venc = ctk.CTkEntry(f2, placeholder_text="Fecha Venc (DD-MM-AAAA)")
        f_venc.pack(side="left", padx=2, fill="x", expand=True)
        
        btn_del = ctk.CTkButton(frame_prod, text="Eliminar", width=60, fg_color="#a94442", hover_color="#843534", 
                               command=lambda: self.eliminar_producto_ui(frame_prod, widgets))
        btn_del.pack(pady=2)

        widgets = {"sku": sku, "lote": lote, "f_elab": f_elab, "f_venc": f_venc, "frame": frame_prod}
        self.productos_widgets.append(widgets)

    def eliminar_producto_ui(self, frame, widgets):
        if len(self.productos_widgets) > 1:
            frame.destroy()
            self.productos_widgets.remove(widgets)
        else:
            messagebox.showwarning("Aviso", "Debe haber al menos un producto.")

    def agregar_fila_adicional(self):
        f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        f.pack(fill="x", pady=2)
        e_nom = ctk.CTkEntry(f, placeholder_text="Nombre", width=140); e_nom.pack(side="left", padx=5)
        e_val = ctk.CTkEntry(f, placeholder_text="Valor", width=320); e_val.pack(side="right", padx=5, fill="x", expand=True)
        self.entradas_adicionales.append((e_nom, e_val))

    def procesar_archivos(self, event):
        archivos = self.splitlist(event.data)
        for f in archivos:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                if f not in self.rutas_imagenes: self.rutas_imagenes.append(f)
        self.drop_label.configure(text=f"{len(self.rutas_imagenes)} imágenes cargadas", text_color="#5ec962")

    def crear_pdf(self):
        if not self.entradas["Empresa"].get().strip() or not self.entradas["Guía"].get().strip():
            messagebox.showwarning("Atención", "Empresa y Guía son obligatorios.")
            return

        tipo = self.modo_var.get()
        empresa = self.entradas["Empresa"].get().strip()
        guia = self.entradas["Guía"].get().strip()
        nombre_pdf = f"Archivo {tipo} {empresa} - {guia}.pdf"
        
        c = canvas.Canvas(nombre_pdf, pagesize=letter)
        ancho, alto = letter
        styles = getSampleStyleSheet()
        style_prod = ParagraphStyle('Justify', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_JUSTIFY)

        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, alto - 50, f"{tipo} - {empresa}")
        y = alto - 80

        c.setFont("Helvetica", 10)
        for campo, entry in self.entradas.items():
            valor = entry.get().strip()
            if valor:
                c.drawString(50, y, f"{campo}: {valor}")
                y -= 15
        
        for e_nom, e_val in self.entradas_adicionales:
            n, v = e_nom.get().strip(), e_val.get().strip()
            if n and v:
                c.drawString(50, y, f"{n}: {v}")
                y -= 15

        y -= 10
        c.line(50, y, ancho-50, y)
        y -= 20

        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, "DETALLE DE PRODUCTOS:")
        y -= 20

        for i, p in enumerate(self.productos_widgets, 1):
            sku, lote = p["sku"].get().strip(), p["lote"].get().strip()
            fe, fv = p["f_elab"].get().strip(), p["f_venc"].get().strip()
            texto_prod = f"<b>Producto {i}:</b> sku: {sku} - lote: {lote} - fecha elab: {fe} - fecha vencim: {fv}"
            p_obj = Paragraph(texto_prod, style_prod)
            w, h = p_obj.wrap(ancho - 100, alto)
            if y - h < 50:
                c.showPage()
                y = alto - 50
            p_obj.drawOn(c, 50, y - h)
            y -= (h + 10)

        c.showPage()
        for ruta in self.rutas_imagenes:
            try:
                c.drawImage(ruta, 50, 50, width=ancho-100, height=alto-100, preserveAspectRatio=True, anchor='c')
                c.showPage()
            except Exception as e: print(f"Error imagen {ruta}: {e}")

        c.save()
        messagebox.showinfo("Éxito", f"PDF generado: {nombre_pdf}")
        self.rutas_imagenes = []
        self.drop_label.configure(text="Arrastra las fotos aquí", text_color="white")

if __name__ == "__main__":
    app = AppGeneradorPDF()
    app.mainloop()