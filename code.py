import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_JUSTIFY
from tkinter import messagebox
from PIL import Image
import os
import sys

def resource_path(relative_path):
    """ Obtiene la ruta absoluta para recursos (iconos) """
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
        
        ancho_app = 700
        alto_pantalla = self.winfo_screenheight()
        alto_app = int(alto_pantalla * 0.85) 
        self.geometry(f"{ancho_app}x{alto_app}")

        # Configuración Drag & Drop
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.procesar_archivos)

        icon_res = resource_path("icono.ico")
        if os.path.exists(icon_res):
            try:
                self.iconbitmap(icon_res)
            except Exception: pass
            
        ctk.set_appearance_mode("dark")
        self.rutas_imagenes = []
        self.entradas_adicionales = [] 
        self.productos_widgets = [] 
        self.imagenes_preview = []

        # --- HEADER ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(self.header_frame, text="Registro de Movimiento", font=("Arial", 22, "bold")).pack(pady=10)
        self.modo_var = ctk.StringVar(value="Recepción")
        ctk.CTkSegmentedButton(self.header_frame, values=["Recepción", "Despacho"], variable=self.modo_var).pack(pady=5)

        # --- SCROLL FRAME ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=650)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # --- CAMPOS ---
        self.entradas = {}
        campos_base = [
            ("Empresa", "Veterquimica"), 
            ("Fecha", ("", "", "")), 
            ("Guía", "869873"), 
            ("Ref", "4500150703"), 
            ("Cantidad Total", "25 pallet x 1000 Kg"),
            ("Contenedor", "TRHU2982251"), 
            ("Chofer", "Roberto Alarcón"),
            ("Patente", "GXXW-33"), 
            ("Rampla", "KDGG-76")
        ]

        for campo, default in campos_base:
            f = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"{campo}:", width=140, anchor="w").pack(side="left", padx=5)
            
            if campo == "Fecha":
                frame_fecha, ed, em, ea = self.crear_widget_fecha(f, default)
                frame_fecha.pack(side="right", padx=5, fill="x", expand=True)
                self.entradas[campo] = (ed, em, ea)
            else:
                entry = ctk.CTkEntry(f, placeholder_text=default)
                entry.pack(side="right", padx=5, fill="x", expand=True)
                self.entradas[campo] = entry

        # --- PRODUCTOS ---
        ctk.CTkLabel(self.scroll_frame, text="Detalle de Productos", font=("Arial", 16, "bold"), text_color="#1f6aa5").pack(pady=(20, 10))
        
        self.container_productos = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.container_productos.pack(fill="x")
        
        self.btn_add_prod = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Producto", 
            command=self.agregar_producto_ui, fg_color="#1f6aa5", hover_color="#154c7a"
        )
        self.btn_add_prod.pack(pady=10)
        
        self.agregar_producto_ui()

        # --- OTROS DATOS ---
        ctk.CTkLabel(self.scroll_frame, text="Otros Datos / Observaciones", font=("Arial", 14, "bold")).pack(pady=(20, 5))
        self.btn_add_field = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Campo Personalizado", 
            command=self.agregar_fila_adicional, fg_color="#28a745", hover_color="#218838"
        )
        self.btn_add_field.pack(pady=5)

        # --- FOOTER ---
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.pack(fill="x", side="bottom", pady=10)

        self.preview_container = ctk.CTkScrollableFrame(
            self.footer_frame, height=80, orientation="horizontal",
            fg_color="#2b2b2b", border_width=2, border_color="#1f6aa5",
            label_text="Arrastra las fotos a la ventana"
        )
        self.preview_container.pack(pady=5, padx=30, fill="x")
        
        self.lbl_info_fotos = ctk.CTkLabel(self.preview_container, text="Sin imágenes cargadas", text_color="gray")
        self.lbl_info_fotos.pack(pady=20)

        ctk.CTkButton(self.footer_frame, text="Generar PDF Final", height=45, command=self.crear_pdf, fg_color="#1f6aa5", font=("Arial", 14, "bold")).pack(pady=10, padx=30, fill="x")

    # --- MÉTODOS AUXILIARES ---

    def obtener_ruta_guardado(self):
        """ Determina dónde guardar el archivo, saliendo del paquete .app si es necesario """
        if getattr(sys, 'frozen', False):
            # Estamos corriendo en un ejecutable (PyInstaller)
            ruta_ejecutable = sys.executable
            
            # Caso macOS Bundle (.app): El ejecutable está en App.app/Contents/MacOS/App
            if "Contents/MacOS" in ruta_ejecutable:
                # Subimos 4 niveles para llegar a la carpeta contenedora de la App
                # 1. .../MacOS
                # 2. .../Contents
                # 3. .../App.app
                # 4. Carpeta donde está la App
                ruta_base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ruta_ejecutable))))
            else:
                # Caso Windows (.exe) o Linux
                ruta_base = os.path.dirname(ruta_ejecutable)
        else:
            # Estamos corriendo como script .py
            ruta_base = os.path.dirname(os.path.abspath(__file__))
            
        return ruta_base

    def crear_widget_fecha(self, parent, defaults=("", "", "")):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        ed = ctk.CTkEntry(frame, width=40, placeholder_text="DD", justify="center")
        if defaults[0]: ed.insert(0, defaults[0])
        ed.pack(side="left", padx=(0, 2))
        em = ctk.CTkEntry(frame, width=40, placeholder_text="MM", justify="center")
        if defaults[1]: em.insert(0, defaults[1])
        em.pack(side="left", padx=2)
        ea = ctk.CTkEntry(frame, width=60, placeholder_text="AAAA", justify="center")
        if defaults[2]: ea.insert(0, defaults[2])
        ea.pack(side="left", padx=2)
        return frame, ed, em, ea

    def agregar_producto_ui(self):
        frame_prod = ctk.CTkFrame(self.container_productos, border_width=1, border_color="#444")
        frame_prod.pack(fill="x", pady=5, padx=5)
        
        f1 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f1.pack(fill="x", padx=5, pady=2)
        nombre = ctk.CTkEntry(f1, placeholder_text="Nombre del Producto", width=200)
        nombre.pack(side="left", padx=2, fill="x", expand=True)
        sku = ctk.CTkEntry(f1, placeholder_text="SKU", width=150)
        sku.pack(side="left", padx=2, fill="x", expand=True)
        
        f2 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f2.pack(fill="x", padx=5, pady=2)
        lote = ctk.CTkEntry(f2, placeholder_text="Lote", width=100)
        lote.pack(side="left", padx=2, fill="x", expand=False)
        
        f_fechas = ctk.CTkFrame(f2, fg_color="transparent")
        f_fechas.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkLabel(f_fechas, text="Elab:", width=40).pack(side="left")
        frm_elab, ed_e, em_e, ea_e = self.crear_widget_fecha(f_fechas)
        frm_elab.pack(side="left", padx=5)
        ctk.CTkLabel(f_fechas, text="Venc:", width=40).pack(side="left", padx=(10, 0))
        frm_venc, ed_v, em_v, ea_v = self.crear_widget_fecha(f_fechas)
        frm_venc.pack(side="left", padx=5)

        widgets = {"nombre": nombre, "sku": sku, "lote": lote, "f_elab": (ed_e, em_e, ea_e), "f_venc": (ed_v, em_v, ea_v), "frame": frame_prod}
        btn_del = ctk.CTkButton(frame_prod, text="Eliminar", width=60, fg_color="#a94442", hover_color="#843534", 
                               command=lambda: self.eliminar_producto_ui(frame_prod, widgets))
        btn_del.pack(pady=2, padx=5, side="right")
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
        nuevas = False
        for f in archivos:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                if f not in self.rutas_imagenes:
                    self.rutas_imagenes.append(f)
                    self.agregar_thumbnail(f)
                    nuevas = True
        if nuevas: self.lbl_info_fotos.pack_forget()

    def agregar_thumbnail(self, ruta):
        try:
            img_pil = Image.open(ruta)
            thumb = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(60, 60))
            self.imagenes_preview.append(thumb)
            f_img = ctk.CTkFrame(self.preview_container, fg_color="transparent")
            f_img.pack(side="left", padx=5, pady=2)
            ctk.CTkLabel(f_img, image=thumb, text="").pack()
            nombre = os.path.basename(ruta)
            if len(nombre) > 10: nombre = nombre[:8] + ".."
            ctk.CTkLabel(f_img, text=nombre, font=("Arial", 10)).pack()
        except Exception: pass

    def obtener_texto_fecha(self, tupla):
        d, m, a = tupla[0].get().strip(), tupla[1].get().strip(), tupla[2].get().strip()
        return f"{d}-{m}-{a}" if d or m or a else ""

    def crear_pdf(self):
        if not self.entradas["Empresa"].get().strip() or not self.entradas["Guía"].get().strip():
            messagebox.showwarning("Atención", "Empresa y Guía son obligatorios.")
            return

        tipo = self.modo_var.get()
        empresa = self.entradas["Empresa"].get().strip()
        guia = self.entradas["Guía"].get().strip()
        nombre_pdf = f"Archivo {tipo} {empresa} - {guia}.pdf"
        
        # --- LÓGICA DE RUTA MODIFICADA ---
        try:
            carpeta_destino = self.obtener_ruta_guardado()
            ruta_completa = os.path.join(carpeta_destino, nombre_pdf)
            
            c = canvas.Canvas(ruta_completa, pagesize=letter)
            ancho, alto = letter
            styles = getSampleStyleSheet()
            style_prod = ParagraphStyle('Justify', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_JUSTIFY)

            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, alto - 50, f"{tipo} - {empresa}")
            y = alto - 80

            c.setFont("Helvetica", 10)
            for campo, widget in self.entradas.items():
                if campo == "Fecha": valor = self.obtener_texto_fecha(widget)
                else: valor = widget.get().strip()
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
                raw = {
                    "nombre": p["nombre"].get().strip(), "sku": p["sku"].get().strip(), "lote": p["lote"].get().strip(),
                    "fecha elab": self.obtener_texto_fecha(p["f_elab"]), "fecha venc": self.obtener_texto_fecha(p["f_venc"])
                }
                txt_list = [f"{k}: {v}" for k, v in raw.items() if v]
                if txt_list:
                    p_obj = Paragraph(f"<b>Producto {i}:</b> {' - '.join(txt_list)}", style_prod)
                    w, h = p_obj.wrap(ancho - 100, alto)
                    if y - h < 50:
                        c.showPage(); y = alto - 50
                    p_obj.drawOn(c, 50, y - h)
                    y -= (h + 10)

            c.showPage()
            for ruta in self.rutas_imagenes:
                try:
                    c.drawImage(ruta, 50, 50, width=ancho-100, height=alto-100, preserveAspectRatio=True, anchor='c')
                    c.showPage()
                except Exception: pass

            c.save()
            messagebox.showinfo("Éxito", f"PDF guardado en:\n{ruta_completa}")
            
            # Limpieza
            self.rutas_imagenes = []
            self.imagenes_preview = []
            for w in self.preview_container.winfo_children():
                if w != self.lbl_info_fotos: w.destroy()
            self.lbl_info_fotos.pack(pady=20)
            
        except PermissionError:
            messagebox.showerror("Error de Permisos", f"No se pudo guardar en:\n{carpeta_destino}\nIntenta mover la App a 'Documentos' o 'Escritorio'.")
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado: {e}")

if __name__ == "__main__":
    app = AppGeneradorPDF()
    app.mainloop()