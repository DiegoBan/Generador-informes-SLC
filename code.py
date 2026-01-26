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
from datetime import datetime
from itertools import cycle

def resource_path(relative_path):
    """ Obtiene la ruta absoluta para recursos (iconos) """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- FUNCIONES RUT ---
def limpiar_rut(texto):
    return "".join([c for c in texto if c.isdigit() or c.upper() == 'K'])

def formatear_rut(texto):
    rut_limpio = limpiar_rut(texto)
    if not rut_limpio: return ""
    if len(rut_limpio) > 1:
        cuerpo = rut_limpio[:-1]
        dv = rut_limpio[-1].upper()
    else:
        return rut_limpio
    try:
        cuerpo_fmt = "{:,}".format(int(cuerpo)).replace(",", ".")
        return f"{cuerpo_fmt}-{dv}"
    except ValueError:
        return texto

def validar_rut_chileno(rut_texto):
    rut_limpio = limpiar_rut(rut_texto)
    if len(rut_limpio) < 2: return False
    cuerpo = rut_limpio[:-1]
    dv_usuario = rut_limpio[-1].upper()
    try:
        reverso = map(int, reversed(str(cuerpo)))
        factores = cycle(range(2, 8))
        s = sum(d * f for d, f in zip(reverso, factores))
        res = (-s) % 11
        if res == 10: dv_calc = 'K'
        elif res == 11: dv_calc = '0'
        else: dv_calc = str(res)
        return dv_calc == dv_usuario
    except ValueError:
        return False

class AppGeneradorPDF(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        
        self.TkdndVersion = TkinterDnD._require(self)
        self.title("Generador - Recepción/Despacho")
        
        ancho_app = 800 
        alto_pantalla = self.winfo_screenheight()
        alto_app = int(alto_pantalla * 0.90) 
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
        
        # Estructuras de datos
        self.rutas_imagenes = []
        self.imagenes_preview = []
        self.productos_widgets = [] 
        self.entradas_base = {}
        self.lista_campos_personalizados = []

        # --- HEADER ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(self.header_frame, text="Registro de Movimiento", font=("Arial", 22, "bold")).pack(pady=10)
        self.modo_var = ctk.StringVar(value="Recepción")
        ctk.CTkSegmentedButton(self.header_frame, values=["Recepción", "Despacho"], variable=self.modo_var).pack(pady=5)

        # --- SCROLL FRAME PRINCIPAL ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=730)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # 1. SECCIÓN FIJA SUPERIOR (Empresa y Fecha)
        self.crear_header_form()

        # 2. SECCIÓN CAMPOS BASE (Fijos)
        self.container_base = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.container_base.pack(fill="x", pady=2)
        
        campos_base_def = [
            ("Guía", "869873"), 
            ("Ref", "4500150703"), 
            ("Cantidad Total", "25 pallet x 1000 Kg"),
            ("Contenedor", "TRHU2982251"), 
            ("Chofer", "Roberto Alarcón"),
            ("Rut", "21.574.101-K"), 
            ("Patente", "GXXW-33"), 
            ("Rampla", "KDGG-76")
        ]
        
        for nombre, placeholder in campos_base_def:
            self.agregar_campo_base(nombre, placeholder)

        # 3. SECCIÓN CAMPOS PERSONALIZADOS
        # NOTA: No lo "packeamos" (mostramos) todavía. Se mostrará dinámicamente.
        self.container_custom = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")

        # BOTÓN AGREGAR CAMPO
        self.btn_add_field = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Campo Personalizado", 
            command=self.agregar_campo_personalizado, 
            fg_color="#28a745", hover_color="#218838"
        )
        self.btn_add_field.pack(pady=10, anchor="w", padx=150)

        # SEPARADOR
        ctk.CTkFrame(self.scroll_frame, height=2, fg_color="#444").pack(fill="x", pady=5, padx=10)

        # --- PRODUCTOS ---
        ctk.CTkLabel(self.scroll_frame, text="Detalle de Productos", font=("Arial", 16, "bold"), text_color="#1f6aa5").pack(pady=(10, 10))
        
        self.container_productos = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.container_productos.pack(fill="x")
        
        self.btn_add_prod = ctk.CTkButton(
            self.scroll_frame, text="+ Agregar Producto", 
            command=self.agregar_producto_ui, fg_color="#1f6aa5", hover_color="#154c7a"
        )
        self.btn_add_prod.pack(pady=10)
        self.agregar_producto_ui()

        # --- SEPARADOR OBS ---
        ctk.CTkFrame(self.scroll_frame, height=2, fg_color="#444").pack(fill="x", pady=(20, 10), padx=10)

        # --- OBSERVACIONES ---
        ctk.CTkLabel(self.scroll_frame, text="Observaciones", font=("Arial", 16, "bold")).pack(anchor="w", padx=10)
        self.txt_observaciones = ctk.CTkTextbox(self.scroll_frame, height=100)
        self.txt_observaciones.pack(fill="x", padx=10, pady=5)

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

    # ------------------------------------------------------------------
    # GESTIÓN DE INTERFAZ (UI)
    # ------------------------------------------------------------------

    def crear_header_form(self):
        # Empresa
        f_emp = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        f_emp.pack(fill="x", pady=2)
        ctk.CTkFrame(f_emp, width=32, height=1, fg_color="transparent").pack(side="left", padx=2) # Spacer
        ctk.CTkLabel(f_emp, text="Empresa:", width=140, anchor="w").pack(side="left", padx=5)
        self.entry_empresa = ctk.CTkEntry(f_emp, placeholder_text="Veterquimica")
        self.entry_empresa.pack(side="left", padx=5, fill="x", expand=True)
        self.habilitacion_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(f_emp, text="Habilitación", variable=self.habilitacion_var).pack(side="right", padx=(10, 5))

        # Fecha
        f_fec = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        f_fec.pack(fill="x", pady=2)
        ctk.CTkFrame(f_fec, width=32, height=1, fg_color="transparent").pack(side="left", padx=2) # Spacer
        ctk.CTkLabel(f_fec, text="Fecha:", width=140, anchor="w").pack(side="left", padx=5)
        self.frame_fecha_container = ctk.CTkFrame(f_fec, fg_color="transparent")
        self.frame_fecha_container.pack(side="right", padx=5, fill="x", expand=True)
        self.usa_fecha_hoy = ctk.BooleanVar(value=True)
        self.chk_hoy = ctk.CTkCheckBox(
            self.frame_fecha_container, text="Usar fecha de hoy", 
            variable=self.usa_fecha_hoy, command=self.toggle_fecha_manual
        )
        self.chk_hoy.pack(side="left", padx=5)
        frm_manual, ed, em, ea = self.crear_widget_fecha(self.frame_fecha_container, ("", "", ""))
        frm_manual.pack(side="left", padx=5)
        self.inputs_fecha_manual = [ed, em, ea]
        self.toggle_fecha_manual()

    def agregar_campo_base(self, nombre, placeholder):
        f = ctk.CTkFrame(self.container_base, fg_color="transparent")
        f.pack(fill="x", pady=2)
        f_spacer = ctk.CTkFrame(f, width=32, height=1, fg_color="transparent")
        f_spacer.pack(side="left", padx=2)
        ctk.CTkLabel(f, text=f"{nombre}:", width=140, anchor="w").pack(side="left", padx=5)
        e_val = ctk.CTkEntry(f, placeholder_text=placeholder, width=320)
        e_val.pack(side="left", padx=5, fill="x", expand=True)
        if nombre == "Rut": e_val.bind("<FocusOut>", lambda event, e=e_val: self.on_rut_focus_out(e))
        ctk.CTkLabel(f, text="", width=40).pack(side="right")
        self.entradas_base[nombre] = e_val

    def agregar_campo_personalizado(self):
        # LÓGICA DE VISIBILIDAD: Si es el primero, mostramos el contenedor
        if not self.lista_campos_personalizados:
            self.container_custom.pack(fill="x", pady=2, after=self.container_base)

        f = ctk.CTkFrame(self.container_custom, fg_color="transparent")
        f.pack(fill="x", pady=2)
        
        item_data = {"frame": f}

        f_controls = ctk.CTkFrame(f, fg_color="transparent", width=30)
        f_controls.pack(side="left", padx=2)
        
        btn_up = ctk.CTkButton(f_controls, text="↑", width=20, height=20, fg_color="#444", 
                               command=lambda: self.mover_personalizado(item_data, -1))
        btn_up.pack(side="top", pady=1)
        btn_down = ctk.CTkButton(f_controls, text="↓", width=20, height=20, fg_color="#444", 
                                 command=lambda: self.mover_personalizado(item_data, 1))
        btn_down.pack(side="top", pady=1)

        e_nom = ctk.CTkEntry(f, placeholder_text="Nombre Campo", width=140)
        e_nom.pack(side="left", padx=5)
        item_data["key_widget"] = e_nom

        e_val = ctk.CTkEntry(f, placeholder_text="Valor", width=320)
        e_val.pack(side="left", padx=5, fill="x", expand=True)
        item_data["val_widget"] = e_val

        btn_del = ctk.CTkButton(f, text="X", width=30, fg_color="#a94442", hover_color="#843534", 
                                command=lambda: self.eliminar_personalizado(item_data))
        btn_del.pack(side="right", padx=5)

        self.lista_campos_personalizados.append(item_data)

    def mover_personalizado(self, item, direccion):
        idx = self.lista_campos_personalizados.index(item)
        new_idx = idx + direccion
        if 0 <= new_idx < len(self.lista_campos_personalizados):
            self.lista_campos_personalizados[idx], self.lista_campos_personalizados[new_idx] = \
                self.lista_campos_personalizados[new_idx], self.lista_campos_personalizados[idx]
            for widget_data in self.lista_campos_personalizados: widget_data["frame"].pack_forget()
            for widget_data in self.lista_campos_personalizados: widget_data["frame"].pack(fill="x", pady=2)

    def eliminar_personalizado(self, item_data):
        item_data["frame"].destroy()
        if item_data in self.lista_campos_personalizados:
            self.lista_campos_personalizados.remove(item_data)
        
        # LÓGICA DE VISIBILIDAD: Si nos quedamos sin campos, ocultamos el contenedor
        if not self.lista_campos_personalizados:
            self.container_custom.pack_forget()

    # ------------------------------------------------------------------
    # LÓGICA GENERAL
    # ------------------------------------------------------------------

    def toggle_fecha_manual(self):
        estado = "disabled" if self.usa_fecha_hoy.get() else "normal"
        color = "#2b2b2b" if self.usa_fecha_hoy.get() else "#343638"
        for widget in self.inputs_fecha_manual:
            widget.configure(state=estado, fg_color=color)

    def on_rut_focus_out(self, entry_widget):
        texto_actual = entry_widget.get()
        if texto_actual:
            texto_fmt = formatear_rut(texto_actual)
            entry_widget.delete(0, "end")
            entry_widget.insert(0, texto_fmt)

    def crear_widget_fecha(self, parent, defaults):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        ed = ctk.CTkEntry(frame, width=40, placeholder_text="DD", justify="center")
        ed.pack(side="left", padx=(0, 2))
        em = ctk.CTkEntry(frame, width=40, placeholder_text="MM", justify="center")
        em.pack(side="left", padx=2)
        ea = ctk.CTkEntry(frame, width=60, placeholder_text="AAAA", justify="center")
        ea.pack(side="left", padx=2)
        return frame, ed, em, ea

    # ------------------------------------------------------------------
    # PRODUCTOS
    # ------------------------------------------------------------------
    def agregar_producto_ui(self):
        frame_prod = ctk.CTkFrame(self.container_productos, border_width=1, border_color="#444")
        frame_prod.pack(fill="x", pady=5, padx=5)
        
        f1 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f1.pack(fill="x", padx=5, pady=2)
        nombre = ctk.CTkEntry(f1, placeholder_text="Nombre del Producto", width=200)
        nombre.pack(side="left", padx=2, fill="x", expand=True)
        sku = ctk.CTkEntry(f1, placeholder_text="SKU", width=100)
        sku.pack(side="left", padx=2, fill="x", expand=False)
        
        f2 = ctk.CTkFrame(frame_prod, fg_color="transparent")
        f2.pack(fill="x", padx=5, pady=2)
        lote = ctk.CTkEntry(f2, placeholder_text="Lote", width=90)
        lote.pack(side="left", padx=2)
        cantidad = ctk.CTkEntry(f2, placeholder_text="Cant.", width=60)
        cantidad.pack(side="left", padx=2)
        
        f_fechas = ctk.CTkFrame(f2, fg_color="transparent")
        f_fechas.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkLabel(f_fechas, text="Elab:", width=35).pack(side="left")
        frm_elab, ed_e, em_e, ea_e = self.crear_widget_fecha(f_fechas, ("", "", ""))
        frm_elab.pack(side="left", padx=2)
        ctk.CTkLabel(f_fechas, text="Venc:", width=35).pack(side="left", padx=(5, 0))
        frm_venc, ed_v, em_v, ea_v = self.crear_widget_fecha(f_fechas, ("", "", ""))
        frm_venc.pack(side="left", padx=2)

        widgets = {
            "nombre": nombre, "sku": sku, "lote": lote, "cantidad": cantidad,
            "f_elab": (ed_e, em_e, ea_e), "f_venc": (ed_v, em_v, ea_v), 
            "frame": frame_prod
        }
        
        btn_del = ctk.CTkButton(frame_prod, text="X", width=30, fg_color="#a94442", hover_color="#843534", 
                               command=lambda: self.eliminar_producto_ui(frame_prod, widgets))
        btn_del.pack(pady=2, padx=5, side="right")
        self.productos_widgets.append(widgets)

    def eliminar_producto_ui(self, frame, widgets):
        if len(self.productos_widgets) > 1:
            frame.destroy()
            self.productos_widgets.remove(widgets)
        else:
            messagebox.showwarning("Aviso", "Debe haber al menos un producto.")

    # ------------------------------------------------------------------
    # FOTOS Y GUARDADO
    # ------------------------------------------------------------------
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

    def obtener_ruta_guardado(self):
        if getattr(sys, 'frozen', False):
            ruta_ejecutable = sys.executable
            if "Contents/MacOS" in ruta_ejecutable:
                ruta_base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ruta_ejecutable))))
            else:
                ruta_base = os.path.dirname(ruta_ejecutable)
        else:
            ruta_base = os.path.dirname(os.path.abspath(__file__))
        return ruta_base

    def obtener_texto_fecha(self, tupla):
        d, m, a = tupla[0].get().strip(), tupla[1].get().strip(), tupla[2].get().strip()
        return f"{d}-{m}-{a}" if d or m or a else ""

    # ------------------------------------------------------------------
    # GENERAR PDF
    # ------------------------------------------------------------------
    def crear_pdf(self):
        errores = []
        
        empresa = self.entry_empresa.get().strip()
        if not empresa: errores.append("- El campo 'Empresa' es obligatorio.")
        
        guia_val = self.entradas_base["Guía"].get().strip()
        if not guia_val: errores.append("- El campo 'Guía' es obligatorio.")
        
        rut_val = self.entradas_base["Rut"].get().strip()
        if rut_val:
            if not validar_rut_chileno(rut_val):
                errores.append(f"- El Rut '{rut_val}' no es válido.")

        if not self.productos_widgets:
            errores.append("- Debe agregar al menos un producto.")
            
        if errores:
            messagebox.showerror("Faltan Datos", "No se puede generar el PDF:\n\n" + "\n".join(errores))
            return

        tipo = self.modo_var.get()
        prefijo_hab = "Habilitación - " if self.habilitacion_var.get() else ""
        nombre_pdf = f"{prefijo_hab}{tipo} {empresa} - {guia_val}.pdf"
        
        try:
            carpeta_destino = self.obtener_ruta_guardado()
            ruta_completa = os.path.join(carpeta_destino, nombre_pdf)
            
            c = canvas.Canvas(ruta_completa, pagesize=letter)
            ancho, alto = letter
            styles = getSampleStyleSheet()
            style_prod = ParagraphStyle('Justify', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_JUSTIFY)
            style_obs = ParagraphStyle('ObsStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=TA_JUSTIFY, leftIndent=25)

            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, alto - 50, f"{prefijo_hab}{tipo} - {empresa}")
            y = alto - 80

            c.setFont("Helvetica", 10)
            
            if self.usa_fecha_hoy.get():
                fecha_str = datetime.now().strftime("%d-%m-%Y")
            else:
                fecha_str = self.obtener_texto_fecha(self.inputs_fecha_manual)
            if fecha_str:
                c.drawString(50, y, f"Fecha: {fecha_str}")
                y -= 15

            orden_base = ["Guía", "Ref", "Cantidad Total", "Contenedor", "Chofer", "Rut", "Patente", "Rampla"]
            for nombre in orden_base:
                valor = self.entradas_base[nombre].get().strip()
                if nombre == "Rut" and not valor: continue 
                if valor:
                    c.drawString(50, y, f"{nombre}: {valor}")
                    y -= 15

            for item in self.lista_campos_personalizados:
                nombre = item["key_widget"].get().strip()
                valor = item["val_widget"].get().strip()
                if nombre and valor:
                    c.drawString(50, y, f"{nombre}: {valor}")
                    y -= 15

            y -= 10
            c.line(50, y, ancho-50, y)
            y -= 20
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, "DETALLE DE PRODUCTOS:")
            y -= 20

            for i, p in enumerate(self.productos_widgets, 1):
                raw = {
                    "Producto": p["nombre"].get().strip(),
                    "SKU": p["sku"].get().strip(),
                    "Lote": p["lote"].get().strip(),
                    "Cant": p["cantidad"].get().strip(),
                    "Elab": self.obtener_texto_fecha(p["f_elab"]),
                    "Venc": self.obtener_texto_fecha(p["f_venc"])
                }
                txt_list = [f"<b>{k}:</b> {v}" for k, v in raw.items() if v]
                if txt_list:
                    texto_final = f"<b>{i}.</b> " + "  |  ".join(txt_list)
                    p_obj = Paragraph(texto_final, style_prod)
                    w, h = p_obj.wrap(ancho - 100, alto)
                    if y - h < 50:
                        c.showPage(); y = alto - 50
                    p_obj.drawOn(c, 50, y - h)
                    y -= (h + 10)

            obs_text = self.txt_observaciones.get("1.0", "end-1c").strip()
            if obs_text:
                y -= 10
                c.line(50, y, ancho-50, y)
                y -= 20
                if y < 50: 
                    c.showPage(); y = alto - 50
                c.setFont("Helvetica-Bold", 11)
                c.drawString(50, y, "OBSERVACIONES:")
                y -= 20
                
                obs_text_html = obs_text.replace('\n', '<br/>')
                p_obs = Paragraph(obs_text_html, style_obs)
                w, h = p_obs.wrap(ancho - 100, alto)
                if y - h < 50:
                    c.showPage(); y = alto - 50
                p_obs.drawOn(c, 50, y - h)
                y -= (h + 10)

            c.showPage()
            for ruta in self.rutas_imagenes:
                try:
                    c.drawImage(ruta, 50, 50, width=ancho-100, height=alto-100, preserveAspectRatio=True, anchor='c')
                    c.showPage()
                except Exception: pass

            c.save()
            messagebox.showinfo("Éxito", f"PDF guardado en:\n{ruta_completa}")
            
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