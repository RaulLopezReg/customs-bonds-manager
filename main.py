import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from datetime import datetime, timedelta
import database

class SistemaFianzas:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Fianzas - Aduana Aérea")
        self.root.geometry("1250x750")
        self.root.config(bg="#f0f0f0")
        
        database.init_db()
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", padding=6, font=('Arial', 10))
        style.configure("Action.TButton", padding=5, font=('Arial', 9, 'bold'))
        style.configure("TLabel", background="#f0f0f0", font=('Arial', 10))
        style.configure("Header.TLabel", font=('Arial', 14, 'bold'))
        
        self.crear_estructura_principal()
        self.mostrar_panel_alertas()

    def crear_estructura_principal(self):
        self.frame_menu = tk.Frame(self.root, bg="#2c3e50", width=220)
        self.frame_menu.pack(side=tk.LEFT, fill=tk.Y)
        self.frame_menu.pack_propagate(False)
        
        lbl_menu = tk.Label(self.frame_menu, text="MENÚ PRINCIPAL", bg="#2c3e50", fg="white", font=('Arial', 12, 'bold'))
        lbl_menu.pack(pady=20)
        
        btn_alertas = tk.Button(self.frame_menu, text="⚠️ Alertas (30 Días)", bg="#34495e", fg="white", bd=0, font=('Arial', 10), command=self.mostrar_panel_alertas)
        btn_alertas.pack(fill=tk.X, pady=5, padx=10)
        
        btn_empresas = tk.Button(self.frame_menu, text="🏢 Directorio Empresas", bg="#34495e", fg="white", bd=0, font=('Arial', 10), command=self.mostrar_registro_empresa)
        btn_empresas.pack(fill=tk.X, pady=5, padx=10)

        btn_fianzas = tk.Button(self.frame_menu, text="📄 Gestión de Fianzas", bg="#34495e", fg="white", bd=0, font=('Arial', 10), command=self.mostrar_registro_fianza)
        btn_fianzas.pack(fill=tk.X, pady=5, padx=10)
        
        self.frame_contenido = tk.Frame(self.root, bg="#f0f0f0")
        self.frame_contenido.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def limpiar_contenido(self):
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()
        self.root.update_idletasks()

    def mostrar_panel_alertas(self):
        self.limpiar_contenido()
        
        ttk.Label(self.frame_contenido, text="⚠️ Fianzas Próximas a Vencer (Notificaciones a 30 Días)", style="Header.TLabel").pack(pady=15, padx=20, anchor="w")
        
        columnas = ("Nro Fianza", "RIF", "Empresa", "Tipo Fianza", "Vencimiento", "Teléfono Contacto")
        self.tabla_alertas = ttk.Treeview(self.frame_contenido, columns=columnas, show="headings", height=15)
        
        for col in columnas:
            self.tabla_alertas.heading(col, text=col)
        self.tabla_alertas.column("Nro Fianza", width=110, anchor="center")
        self.tabla_alertas.column("RIF", width=110, anchor="center")
        self.tabla_alertas.column("Empresa", width=250)
        self.tabla_alertas.column("Tipo Fianza", width=180)
        self.tabla_alertas.column("Vencimiento", width=110, anchor="center")
        self.tabla_alertas.column("Teléfono Contacto", width=130, anchor="center")
            
        self.tabla_alertas.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        self.root.update_idletasks()
        
        alertas = database.obtener_alertas_vencimiento()
        for a in alertas:
            self.tabla_alertas.insert("", tk.END, values=a)

        if not alertas:
            ttk.Label(self.frame_contenido, text="✅ No hay fianzas vigentes próximas a vencer.", font=('Arial', 11, 'italic'), foreground="green").pack(pady=10)

    def mostrar_registro_empresa(self):
        self.limpiar_contenido()
        
        ttk.Label(self.frame_contenido, text="🏢 Directorio de Agentes y Empresas", style="Header.TLabel").pack(pady=10, padx=20, anchor="w")
        
        frame_form = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_form.pack(padx=20, fill=tk.X)
        
        # Fila 0
        ttk.Label(frame_form, text="RIF (Ej. J-12345678-9):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_rif = ttk.Entry(frame_form, width=25)
        self.entry_rif.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(frame_form, text="Razón Social / Nombre:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_nombre = ttk.Entry(frame_form, width=35)
        self.entry_nombre.grid(row=0, column=3, padx=5, pady=5)
        
        # Fila 1
        ttk.Label(frame_form, text="Teléfono de Contacto:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_tlf = ttk.Entry(frame_form, width=25)
        self.entry_tlf.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(frame_form, text="Correo Electrónico:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.entry_correo = ttk.Entry(frame_form, width=35)
        self.entry_correo.grid(row=1, column=3, padx=5, pady=5)

        # Fila 2: Representante Legal
        ttk.Label(frame_form, text="Representante Legal:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.entry_rep_legal = ttk.Entry(frame_form, width=35)
        self.entry_rep_legal.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky="w")

        columnas = ("RIF", "Razón Social", "Teléfono", "Correo", "Representante Legal")
        self.tabla_empresas = ttk.Treeview(self.frame_contenido, columns=columnas, show="headings", height=8)
        
        def cargar_tabla():
            for i in self.tabla_empresas.get_children():
                self.tabla_empresas.delete(i)
            for row in database.obtener_empresas():
                self.tabla_empresas.insert("", tk.END, values=row)

        def guardar():
            rif = self.entry_rif.get().strip()
            nombre = self.entry_nombre.get().strip()
            tlf = self.entry_tlf.get().strip()
            correo = self.entry_correo.get().strip()
            rep_legal = self.entry_rep_legal.get().strip()

            if len(rif) < 8 or not nombre:
                messagebox.showerror("Error", "El RIF debe tener al menos 8 caracteres y la Razón Social es obligatoria.")
                return
            database.guardar_empresa(rif, nombre, tlf, correo, rep_legal)
            limpiar_campos()
            cargar_tabla()
            messagebox.showinfo("Éxito", "Empresa guardada correctamente.")

        def limpiar_campos():
            self.entry_rif.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_tlf.delete(0, tk.END)
            self.entry_correo.delete(0, tk.END)
            self.entry_rep_legal.delete(0, tk.END)

        def seleccionar_para_editar(event):
            selected = self.tabla_empresas.selection()
            if selected:
                item = self.tabla_empresas.item(selected[0])['values']
                limpiar_campos()
                self.entry_rif.insert(0, item[0])
                self.entry_nombre.insert(0, item[1])
                self.entry_tlf.insert(0, str(item[2]) if item[2] != 'None' else "")
                self.entry_correo.insert(0, str(item[3]) if item[3] != 'None' else "")
                self.entry_rep_legal.insert(0, str(item[4]) if len(item) > 4 and item[4] != 'None' else "")

        def importar_excel_empresas():
            ruta_archivo = filedialog.askopenfilename(
                title="Seleccionar archivo Excel/CSV de Empresas",
                filetypes=[("Archivos CSV / Excel", "*.csv"), ("Todos los archivos", "*.*")]
            )

            if not ruta_archivo:
                return

            try:
                empresas_a_importar = []
                with open(ruta_archivo, mode='r', encoding='utf-8-sig') as archivo:
                    linea_muestra = archivo.readline()
                    archivo.seek(0)
                    delimitador = ';' if ';' in linea_muestra else ','
                    
                    reader = csv.reader(archivo, delimiter=delimitador)
                    header = next(reader, None)  # Omite la primera línea si es encabezado
                    
                    for fila in reader:
                        if fila and len(fila) >= 2:
                            empresas_a_importar.append(fila)

                if not empresas_a_importar:
                    messagebox.showwarning("Archivo Vacío", "No se encontraron filas con datos válidos para importar.")
                    return

                total_importados = database.importar_empresas_masivo(empresas_a_importar)
                cargar_tabla()
                messagebox.showinfo("Importación Exitosa", f"Se registraron/actualizaron {total_importados} empresas desde el archivo Excel.")
            except Exception as e:
                messagebox.showerror("Error de Importación", f"No se pudo procesar el archivo especificado:\n{e}")

        def exportar_excel_empresas():
            registros = database.obtener_empresas()
            if not registros:
                messagebox.showwarning("Sin datos", "No hay empresas registradas para exportar.")
                return

            fecha_actual = datetime.now().strftime("%Y%m%d_%H%M")
            ruta_archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Archivo Excel", "*.csv")],
                title="Guardar Directorio de Empresas",
                initialfile=f"Directorio_Empresas_{fecha_actual}.csv"
            )

            if not ruta_archivo:
                return 

            try:
                with open(ruta_archivo, mode='w', newline='', encoding='utf-8-sig') as archivo:
                    writer = csv.writer(archivo, delimiter=';')
                    writer.writerow(["RIF", "Razón Social", "Teléfono", "Correo", "Representante Legal"])
                    for fila in registros:
                        writer.writerow(fila)
                        
                messagebox.showinfo("Reporte Generado", f"El directorio fue exportado exitosamente a:\n{ruta_archivo}")
            except Exception as e:
                messagebox.showerror("Error de Exportación", f"No se pudo guardar el archivo:\n{e}")

        frame_btn = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_btn.pack(padx=20, pady=10, fill=tk.X)
        ttk.Button(frame_btn, text="💾 Guardar / Actualizar", command=guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn, text="🧹 Limpiar Campos", command=limpiar_campos).pack(side=tk.LEFT, padx=5)

        for col in columnas:
            self.tabla_empresas.heading(col, text=col)
        self.tabla_empresas.column("RIF", width=110, anchor="center")
        self.tabla_empresas.column("Razón Social", width=220)
        self.tabla_empresas.column("Teléfono", width=110, anchor="center")
        self.tabla_empresas.column("Correo", width=180)
        self.tabla_empresas.column("Representante Legal", width=200)
        
        self.tabla_empresas.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        self.tabla_empresas.bind("<<TreeviewSelect>>", seleccionar_para_editar)

        def eliminar():
            selected = self.tabla_empresas.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Seleccione una empresa para eliminar.")
                return
            rif = self.tabla_empresas.item(selected[0])['values'][0]
            if messagebox.askyesno("Confirmar", f"¿Desea eliminar la empresa con RIF {rif}?"):
                exito, mensaje = database.eliminar_empresa(rif)
                if exito:
                    messagebox.showinfo("Éxito", mensaje)
                    limpiar_campos()
                    cargar_tabla()
                else:
                    messagebox.showerror("Acción Denegada", mensaje)

        frame_acciones = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_acciones.pack(padx=20, pady=5, fill=tk.X)
        ttk.Button(frame_acciones, text="🗑️ Eliminar Seleccionado", style="Action.TButton", command=eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_acciones, text="📥 Importar desde Excel", style="Action.TButton", command=importar_excel_empresas).pack(side=tk.LEFT, padx=10)
        ttk.Button(frame_acciones, text="📊 Exportar a Excel", style="Action.TButton", command=exportar_excel_empresas).pack(side=tk.LEFT, padx=10)

        self.root.update_idletasks()
        cargar_tabla()

    def mostrar_registro_fianza(self):
        self.limpiar_contenido()
        
        ttk.Label(self.frame_contenido, text="📄 Gestión de Fianzas", style="Header.TLabel").pack(pady=10, padx=20, anchor="w")
        
        frame_form = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_form.pack(padx=20, fill=tk.X)
        
        # Fila 0
        ttk.Label(frame_form, text="Nro de Fianza:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_fianza = ttk.Entry(frame_form, width=25)
        self.entry_fianza.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(frame_form, text="RIF Empresa:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_rif_f = ttk.Entry(frame_form, width=25)
        self.entry_rif_f.grid(row=0, column=3, padx=5, pady=5)
        
        # Fila 1
        ttk.Label(frame_form, text="Tipo de Fianza:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.combo_tipo = ttk.Combobox(frame_form, values=database.obtener_tipos_fianza(), width=23, state="readonly")
        if self.combo_tipo['values']: self.combo_tipo.current(0)
        self.combo_tipo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Estatus:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.combo_estatus = ttk.Combobox(frame_form, values=database.obtener_estatus_fianza(), width=23, state="readonly")
        if self.combo_estatus['values']: self.combo_estatus.current(0)
        self.combo_estatus.grid(row=1, column=3, padx=5, pady=5)

        # Fila 2
        ttk.Label(frame_form, text="Monto Asegurado:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.entry_monto = ttk.Entry(frame_form, width=25)
        self.entry_monto.insert(0, "0.0")
        self.entry_monto.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Fecha Emisión (AAAA-MM-DD):").grid(row=2, column=2, padx=5, pady=5, sticky="w")
        self.entry_emision = ttk.Entry(frame_form, width=25)
        self.entry_emision.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_emision.grid(row=2, column=3, padx=5, pady=5)

        # Fila 3
        ttk.Label(frame_form, text="Fecha Vencimiento:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.entry_vencimiento = ttk.Entry(frame_form, width=25)
        self.entry_vencimiento.insert(0, (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d"))
        self.entry_vencimiento.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Observaciones:").grid(row=3, column=2, padx=5, pady=5, sticky="w")
        self.entry_obs = ttk.Entry(frame_form, width=25)
        self.entry_obs.grid(row=3, column=3, padx=5, pady=5)
        
        # Fila 4: Ubicación Física
        ttk.Label(frame_form, text="Ubicación Física (Gabinete):").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.entry_ubicacion = ttk.Entry(frame_form, width=25)
        self.entry_ubicacion.grid(row=4, column=1, padx=5, pady=5)

        # ==========================================
        # PANEL DE BÚSQUEDA Y FILTRADO POR RIF
        # ==========================================
        frame_busqueda = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_busqueda.pack(padx=20, pady=(10, 0), fill=tk.X)
        
        ttk.Label(frame_busqueda, text="🔍 Filtrar por RIF de Empresa:").pack(side=tk.LEFT, padx=5)
        self.entry_busqueda_rif = ttk.Entry(frame_busqueda, width=25)
        self.entry_busqueda_rif.pack(side=tk.LEFT, padx=5)
        
        def ejecutar_busqueda():
            cargar_tabla(self.entry_busqueda_rif.get().strip())
            
        def restablecer_busqueda():
            self.entry_busqueda_rif.delete(0, tk.END)
            cargar_tabla()

        ttk.Button(frame_busqueda, text="Buscar", command=ejecutar_busqueda).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_busqueda, text="Mostrar Todas", command=restablecer_busqueda).pack(side=tk.LEFT, padx=5)

        # ==========================================
        # TABLA DE FIANZAS
        # ==========================================
        columnas = ("Nro Fianza", "RIF", "Empresa", "Tipo Fianza", "Estatus", "Emisión", "Vencimiento", "Monto", "Ubicación", "Observaciones")
        self.tabla_fianzas = ttk.Treeview(self.frame_contenido, columns=columnas, show="headings", height=8)

        def cargar_tabla(filtro=""):
            for i in self.tabla_fianzas.get_children():
                self.tabla_fianzas.delete(i)
            for row in database.obtener_fianzas(filtro):
                self.tabla_fianzas.insert("", tk.END, values=row)

        def guardar():
            nro = self.entry_fianza.get().strip()
            rif = self.entry_rif_f.get().strip()
            emision = self.entry_emision.get().strip()
            vencimiento = self.entry_vencimiento.get().strip()
            obs = self.entry_obs.get().strip()
            ubicacion = self.entry_ubicacion.get().strip()
            
            try:
                monto = float(self.entry_monto.get().strip() or 0.0)
            except ValueError:
                messagebox.showerror("Error", "El monto asegurado debe ser numérico.")
                return

            if not nro or not rif or len(emision) != 10 or len(vencimiento) != 10:
                messagebox.showerror("Error", "Revise los campos obligatorios y fechas (AAAA-MM-DD).")
                return
            
            empresas_existentes = [e[0] for e in database.obtener_empresas()]
            if rif.upper() not in empresas_existentes:
                messagebox.showwarning("Atención", "El RIF no está registrado en el Directorio de Empresas.")
                return

            database.guardar_fianza(nro, rif, self.combo_tipo.get(), self.combo_estatus.get(), emision, vencimiento, monto, obs, ubicacion)
            limpiar_campos()
            cargar_tabla(self.entry_busqueda_rif.get().strip())
            messagebox.showinfo("Éxito", "Fianza guardada correctamente.")

        def limpiar_campos():
            self.entry_fianza.delete(0, tk.END)
            self.entry_rif_f.delete(0, tk.END)
            if self.combo_tipo['values']: self.combo_tipo.current(0)
            if self.combo_estatus['values']: self.combo_estatus.current(0)
            self.entry_monto.delete(0, tk.END)
            self.entry_monto.insert(0, "0.0")
            self.entry_emision.delete(0, tk.END)
            self.entry_emision.insert(0, datetime.now().strftime("%Y-%m-%d"))
            self.entry_vencimiento.delete(0, tk.END)
            self.entry_vencimiento.insert(0, (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d"))
            self.entry_obs.delete(0, tk.END)
            self.entry_ubicacion.delete(0, tk.END)

        def seleccionar_para_editar(event):
            selected = self.tabla_fianzas.selection()
            if selected:
                item = self.tabla_fianzas.item(selected[0])['values']
                limpiar_campos()
                self.entry_fianza.insert(0, item[0])
                self.entry_rif_f.insert(0, item[1])
                self.combo_tipo.set(item[3])
                self.combo_estatus.set(item[4])
                self.entry_emision.delete(0, tk.END)
                self.entry_emision.insert(0, item[5])
                self.entry_vencimiento.delete(0, tk.END)
                self.entry_vencimiento.insert(0, item[6])
                self.entry_monto.delete(0, tk.END)
                self.entry_monto.insert(0, str(item[7]))
                self.entry_ubicacion.insert(0, str(item[8]) if item[8] != 'None' else "")
                self.entry_obs.insert(0, str(item[9]) if item[9] != 'None' else "")

        def eliminar():
            selected = self.tabla_fianzas.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Seleccione una fianza para eliminar.")
                return
            fianza_num = self.tabla_fianzas.item(selected[0])['values'][0]
            if messagebox.askyesno("Confirmar", f"¿Desea eliminar la fianza Nro {fianza_num}?"):
                database.eliminar_fianza(fianza_num)
                limpiar_campos()
                cargar_tabla(self.entry_busqueda_rif.get().strip())

        def exportar_excel_fianzas():
            filtro_actual = self.entry_busqueda_rif.get().strip()
            registros = database.obtener_fianzas(filtro_actual)
            
            if not registros:
                messagebox.showwarning("Sin datos", "No hay registros para exportar con el filtro actual.")
                return

            fecha_actual = datetime.now().strftime("%Y%m%d_%H%M")
            ruta_archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Archivo Excel", "*.csv")],
                title="Guardar Reporte de Fianzas",
                initialfile=f"Reporte_Fianzas_{fecha_actual}.csv"
            )

            if not ruta_archivo:
                return 

            try:
                with open(ruta_archivo, mode='w', newline='', encoding='utf-8-sig') as archivo:
                    writer = csv.writer(archivo, delimiter=';')
                    writer.writerow(["Nro Fianza", "RIF Empresa", "Nombre Empresa", "Tipo Fianza", "Estatus", "Emisión", "Vencimiento", "Monto Asegurado", "Ubicación", "Observaciones"])
                    for fila in registros:
                        writer.writerow(fila)
                        
                messagebox.showinfo("Reporte Generado", f"El reporte fue exportado exitosamente a:\n{ruta_archivo}")
            except Exception as e:
                messagebox.showerror("Error de Exportación", f"No se pudo guardar el archivo:\n{e}")

        # Botones Formulario Fianzas
        frame_btn = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_btn.pack(padx=20, pady=10, fill=tk.X)
        ttk.Button(frame_btn, text="💾 Guardar / Actualizar Fianza", command=guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn, text="🧹 Limpiar Campos", command=limpiar_campos).pack(side=tk.LEFT, padx=5)

        for col in columnas:
            self.tabla_fianzas.heading(col, text=col)
            
        self.tabla_fianzas.column("Nro Fianza", width=85, anchor="center")
        self.tabla_fianzas.column("RIF", width=95, anchor="center")
        self.tabla_fianzas.column("Empresa", width=140)
        self.tabla_fianzas.column("Tipo Fianza", width=130, anchor="center")
        self.tabla_fianzas.column("Estatus", width=80, anchor="center")
        self.tabla_fianzas.column("Emisión", width=75, anchor="center")
        self.tabla_fianzas.column("Vencimiento", width=75, anchor="center")
        self.tabla_fianzas.column("Monto", width=75, anchor="e")
        self.tabla_fianzas.column("Ubicación", width=100)
        self.tabla_fianzas.column("Observaciones", width=110)
        
        self.tabla_fianzas.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        self.tabla_fianzas.bind("<<TreeviewSelect>>", seleccionar_para_editar)

        frame_acciones = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_acciones.pack(padx=20, pady=5, fill=tk.X)
        ttk.Button(frame_acciones, text="🗑️ Eliminar Seleccionada", style="Action.TButton", command=eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_acciones, text="📊 Exportar a Excel", style="Action.TButton", command=exportar_excel_fianzas).pack(side=tk.LEFT, padx=20)

        self.root.update_idletasks()
        cargar_tabla()

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaFianzas(root)
    root.mainloop()