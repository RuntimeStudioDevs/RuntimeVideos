#!/usr/bin/env python3
"""Panel de configuración de RuntimeVideos (Windows). Solo biblioteca estándar (tkinter).

Doble clic en este archivo (se abre con pythonw, sin consola). Pestañas:
  Herramientas · Claves API · Proyectos · Ubicaciones

No sondea en segundo plano: comprueba al abrir y con «Actualizar». Nunca modifica project.json.
Guarda solo configuracion/panel.json (ventana) y, si lo pides, las claves (ver credenciales.py).
"""
import json
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import credenciales  # noqa: E402
import doctor  # noqa: E402

AJUSTES = os.path.join(credenciales.CARPETA_CONFIG, "panel.json")
ICONOS = {"OK": "✔", "FALTA": "✖", "ERROR": "!", "NO_COMPROBABLE": "?"}
ETIQUETAS = {"OK": "OK", "FALTA": "FALTA", "ERROR": "ERROR", "NO_COMPROBABLE": "MANUAL"}
COLORES = {"OK": "#1a7f37", "FALTA": "#b42318", "ERROR": "#b54708", "NO_COMPROBABLE": "#667085"}
NIVELES = [("OBLIGATORIA", "Obligatorias"), ("RECOMENDADA", "Recomendadas"), ("OPCIONAL", "Opcionales")]


def _mb(n):
    if n is None:
        return "—"
    return f"{n / 2**30:.1f} GB" if n >= 2**30 else f"{n / 2**20:.0f} MB" if n >= 2**20 else f"{n / 1024:.0f} KB"


class Panel(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RuntimeVideos · Panel")
        self.ajustes = self._cargar_ajustes()
        self.escala = max(1.0, self.winfo_fpixels("1i") / 96)  # escalado de pantalla de Windows
        self.geometry(self.ajustes.get("geometria", f"{self.px(500)}x{self.px(620)}"))
        self.minsize(self.px(400), self.px(460))
        self.resultado = None
        self._cola = queue.Queue()
        self._ocupado = False
        self._instalando = False
        self._vigilando = False

        barra = ttk.Frame(self, padding=(8, 6))
        barra.pack(fill="x")
        ttk.Label(barra, text="RuntimeVideos", font=("Segoe UI", 11, "bold")).pack(side="left")
        self.var_encima = tk.BooleanVar(value=self.ajustes.get("siempre_encima", True))
        ttk.Checkbutton(barra, text="Siempre encima", variable=self.var_encima,
                        command=self._aplicar_encima).pack(side="right")
        self.btn_actualizar = ttk.Button(barra, text="Actualizar", command=self.actualizar)
        self.btn_actualizar.pack(side="right", padx=6)
        self.estado = ttk.Label(self, text="", foreground="#667085", padding=(8, 0))
        self.estado.pack(fill="x")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=6, pady=6)
        self._tab_herramientas()
        self._tab_claves()
        self._tab_proyectos()
        self._tab_ubicaciones()
        self.nb.select(min(self.ajustes.get("pestana", 0), 3))

        self._aplicar_encima()
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.after(50, self.actualizar)

    def px(self, n):
        return int(n * self.escala)

    def _etiqueta(self, padre, **kw):
        """Etiqueta que ajusta el salto de línea al ancho disponible."""
        lbl = ttk.Label(padre, justify="left", **kw)
        lbl.bind("<Configure>", lambda e: e.widget.config(wraplength=max(e.width - 4, 100)))
        return lbl

    # ------------------------------------------------------------------ ajustes
    def _cargar_ajustes(self):
        try:
            with open(AJUSTES, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def _cerrar(self):
        self.ajustes.update(geometria=self.geometry(), siempre_encima=self.var_encima.get(),
                            pestana=self.nb.index(self.nb.select()))
        try:
            os.makedirs(credenciales.CARPETA_CONFIG, exist_ok=True)
            with open(AJUSTES, "w", encoding="utf-8") as f:
                json.dump(self.ajustes, f, indent=2)
        except OSError:
            pass
        self.destroy()

    def _aplicar_encima(self):
        self.attributes("-topmost", self.var_encima.get())

    # ------------------------------------------------------------------ hilo de comprobación
    def actualizar(self):
        if self._ocupado:
            return
        self._ocupado = True
        self.btn_actualizar.state(["disabled"])
        self.estado.config(text="Comprobando herramientas…")
        threading.Thread(target=lambda: self._cola.put(("revision", self._revisar_seguro())), daemon=True).start()
        self._iniciar_vigilancia()

    @staticmethod
    def _revisar_seguro():
        try:
            return doctor.revisar()
        except Exception as e:  # noqa: BLE001 — se muestra en la barra de estado
            return {"error": str(e)}

    def _iniciar_vigilancia(self):
        if not self._vigilando:
            self._vigilando = True
            self.after(120, self._vigilar_cola)

    def _vigilar_cola(self):
        """Lee mensajes de los hilos. Solo corre mientras hay trabajo: en reposo no hay sondeo."""
        try:
            while True:
                tipo, dato = self._cola.get_nowait()
                if tipo == "revision":
                    self._ocupado = False
                    self.btn_actualizar.state(["!disabled"])
                    self._pintar(dato)
                elif tipo == "linea":
                    self._log_escribir(dato)
                elif tipo == "fin_instalacion":
                    self._fin_instalacion(dato)
        except queue.Empty:
            pass
        if self._ocupado or self._instalando:
            self.after(120, self._vigilar_cola)
        else:
            self._vigilando = False

    def _pintar(self, r):
        if "error" in r:
            self.estado.config(text="Error al comprobar: " + r["error"][:120])
            return
        self.resultado = r
        faltan = [h for h in r["herramientas"] if h["estado"] in ("FALTA", "ERROR") and h["nivel"] != "OPCIONAL"]
        self.estado.config(text=f"Revisado {r['revisado'][11:16]} · "
                                + ("todo lo necesario está instalado" if not faltan
                                   else f"faltan {len(faltan)} herramientas necesarias"))
        self._pintar_herramientas(r)
        self._pintar_claves()
        self._pintar_proyectos(r)
        self._pintar_ubicaciones(r)

    # ------------------------------------------------------------------ Herramientas
    def _tab_herramientas(self):
        f = ttk.Frame(self.nb, padding=6)
        self.nb.add(f, text="Herramientas")
        self.lbl_avisos = self._etiqueta(f, text="", foreground="#b54708")
        self.lbl_avisos.pack(fill="x")
        self.tv_h = ttk.Treeview(f, columns=("estado", "version"), show="tree headings", height=12)
        self.tv_h.heading("#0", text="Herramienta")
        self.tv_h.heading("estado", text="Estado")
        self.tv_h.heading("version", text="Versión")
        self.tv_h.column("#0", width=self.px(190))
        self.tv_h.column("estado", width=self.px(80), anchor="center")
        self.tv_h.column("version", width=self.px(170))
        for est, color in COLORES.items():
            self.tv_h.tag_configure(est, foreground=color)
        self.tv_h.pack(fill="both", expand=True, pady=4)
        self.tv_h.bind("<<TreeviewSelect>>", lambda e: self._detalle_herramienta())
        self.lbl_det_h = self._etiqueta(f, text="Selecciona una herramienta.")
        self.lbl_det_h.pack(fill="x")
        self.btn_instalar = ttk.Button(f, text="Instalar…", command=self._instalar, state="disabled")
        self.btn_instalar.pack(anchor="e", pady=4)

    def _pintar_herramientas(self, r):
        avisos = r["avisos"]
        self.lbl_avisos.config(text="\n".join("⚠ " + a for a in avisos))
        sel = self.tv_h.selection()
        self.tv_h.delete(*self.tv_h.get_children())
        for nivel, titulo in NIVELES:
            padre = self.tv_h.insert("", "end", text=titulo, open=True)
            for h in (x for x in r["herramientas"] if x["nivel"] == nivel):
                self.tv_h.insert(padre, "end", iid=h["id"], text=h["nombre"],
                                 values=(f"{ICONOS.get(h['estado'], '')} {ETIQUETAS.get(h['estado'], h['estado'])}", h["version"] or ""),
                                 tags=(h["estado"],))
        if sel and self.tv_h.exists(sel[0]):
            self.tv_h.selection_set(sel[0])
        self._detalle_herramienta()

    def _herramienta_sel(self):
        sel = self.tv_h.selection()
        if not sel or not self.resultado:
            return None
        return next((h for h in self.resultado["herramientas"] if h["id"] == sel[0]), None)

    def _detalle_herramienta(self):
        h = self._herramienta_sel()
        if not h:
            self.lbl_det_h.config(text="Selecciona una herramienta.")
            self.btn_instalar.state(["disabled"])
            return
        partes = [f"{h['nombre']}: {h['para']}."]
        if h.get("ruta"):
            partes.append(f"Ruta: {h['ruta']}")
        for otra in h.get("otras_rutas") or []:
            partes.append(f"Otra copia (no se usa): {otra}")
        if h.get("nota"):
            partes.append(h["nota"])
        if h["estado"] != "OK":
            partes.append(f"Tamaño aproximado: {h.get('tamano_aprox') or 'DESCONOCIDO'}")
        self.lbl_det_h.config(text="\n".join(partes))
        puede = h["estado"] in ("FALTA", "ERROR") and h["instalable"] and not self._instalando
        self.btn_instalar.state(["!disabled"] if puede else ["disabled"])

    def _instalar(self):
        h = self._herramienta_sel()
        if not h:
            return
        cmd = doctor.comando_instalacion(h["id"])
        texto = (f"Se instalará: {h['nombre']}\nTamaño aproximado: {h.get('tamano_aprox') or 'DESCONOCIDO'}\n"
                 f"Necesita conexión a internet.\n\nComando:\n{' '.join(cmd)}\n\n¿Instalar ahora?")
        if not messagebox.askyesno("Instalar", texto, parent=self):
            return
        self._instalando = True
        self.btn_instalar.state(["disabled"])
        self._abrir_log(h["nombre"])
        cola = self._cola

        def trabajo():
            try:
                rc = doctor.instalar(h["id"], al_escribir=lambda l: cola.put(("linea", l)))
            except Exception as e:  # noqa: BLE001
                cola.put(("linea", f"Error: {e}"))
                rc = 1
            cola.put(("fin_instalacion", (h["nombre"], rc)))

        threading.Thread(target=trabajo, daemon=True).start()
        self._iniciar_vigilancia()

    def _abrir_log(self, nombre):
        self.log_win = tk.Toplevel(self)
        self.log_win.title(f"Instalando {nombre}")
        self.log_win.geometry(f"{self.px(560)}x{self.px(320)}")
        self.log_win.attributes("-topmost", self.var_encima.get())
        self.log_txt = tk.Text(self.log_win, wrap="word", font=("Consolas", 9))
        self.log_txt.pack(fill="both", expand=True)

    def _log_escribir(self, linea):
        if getattr(self, "log_win", None) and self.log_win.winfo_exists():
            self.log_txt.insert("end", linea + "\n")
            self.log_txt.see("end")

    def _fin_instalacion(self, dato):
        nombre, rc = dato
        self._instalando = False
        self._log_escribir("✔ Instalación terminada." if rc == 0 else "✖ La instalación falló; revisa el registro.")
        if rc != 0:
            messagebox.showerror("Instalar", f"No se pudo instalar {nombre} (código {rc}).", parent=self)
        self.actualizar()

    # ------------------------------------------------------------------ Claves
    def _tab_claves(self):
        f = ttk.Frame(self.nb, padding=8)
        self.nb.add(f, text="Claves API")
        self._etiqueta(f, foreground="#475467", text=(
            "Cada usuario aporta solo las claves de los proveedores que quiera usar (BYOK). "
            "Se guardan cifradas por Windows para tu usuario: en el Administrador de credenciales y, "
            "como respaldo, en configuracion/claves.json (cifrado, fuera de git). "
            "Revisa la privacidad de cada proveedor (AGENTS.md §5).")).pack(fill="x", pady=(0, 6))

        cont = ttk.Frame(f)
        cont.pack(fill="both", expand=True)
        canvas = tk.Canvas(cont, highlightthickness=0, borderwidth=0)
        sb = ttk.Scrollbar(cont, orient="vertical", command=canvas.yview)
        interior = ttk.Frame(canvas)
        win_id = canvas.create_window((0, 0), window=interior, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        interior.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))

        def _wheel(e):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _wheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        self.claves_ui = {}
        grupos = getattr(credenciales, "GRUPOS_CLAVES", [("Claves API", list(credenciales.CLAVES.items()))])
        for titulo, items in grupos:
            ttk.Label(interior, text=titulo, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(6, 2))
            for nombre, para in items:
                caja = ttk.LabelFrame(interior, text=nombre, padding=6)
                caja.pack(fill="x", pady=3, padx=(0, 4))
                self._etiqueta(caja, text=para, foreground="#475467").grid(row=0, column=0, columnspan=4, sticky="we")
                lbl = ttk.Label(caja, text="")
                lbl.grid(row=1, column=0, columnspan=4, sticky="w", pady=2)
                ent = ttk.Entry(caja, show="•", width=30)
                ent.grid(row=2, column=0, columnspan=2, sticky="we", pady=2)
                v_json = tk.BooleanVar(value=True)
                v_var = tk.BooleanVar(value=False)
                ttk.Checkbutton(caja, text="Respaldo JSON cifrado", variable=v_json).grid(row=3, column=0, sticky="w")
                ttk.Checkbutton(caja, text="Variable de entorno", variable=v_var).grid(row=3, column=1, sticky="w")
                ttk.Button(caja, text="Guardar", command=lambda n=nombre: self._guardar_clave(n)).grid(row=2, column=2, padx=4)
                ttk.Button(caja, text="Borrar", command=lambda n=nombre: self._borrar_clave(n)).grid(row=2, column=3)
                caja.columnconfigure(0, weight=1)
                self.claves_ui[nombre] = (lbl, ent, v_json, v_var)

    def _pintar_claves(self):
        for nombre, (lbl, _ent, _j, _v) in self.claves_ui.items():
            fuentes = credenciales.estado(nombre)
            if fuentes:
                valor, _ = credenciales.resolver(nombre)
                lbl.config(text=f"✔ Guardada ({credenciales.mascara(valor)}) · en: {', '.join(fuentes)}",
                           foreground=COLORES["OK"])
            else:
                lbl.config(text="✖ No configurada", foreground=COLORES["NO_COMPROBABLE"])

    def _guardar_clave(self, nombre):
        lbl, ent, v_json, v_var = self.claves_ui[nombre]
        valor = ent.get().strip()
        if not valor:
            messagebox.showwarning("Claves", "Pega la clave en el campo antes de guardar.", parent=self)
            return
        try:
            credenciales.guardar(nombre, valor, en_json=v_json.get(), en_variable=v_var.get())
        except credenciales.ErrorCredenciales as e:
            messagebox.showerror("Claves", str(e), parent=self)
            return
        finally:
            ent.delete(0, "end")
        self._pintar_claves()

    def _borrar_clave(self, nombre):
        if not credenciales.estado(nombre):
            return
        if not messagebox.askyesno("Claves", f"¿Borrar {nombre} de todas las fuentes de este equipo?", parent=self):
            return
        try:
            credenciales.borrar(nombre)
        except credenciales.ErrorCredenciales as e:
            messagebox.showerror("Claves", str(e), parent=self)
        self._pintar_claves()

    # ------------------------------------------------------------------ Proyectos
    def _tab_proyectos(self):
        f = ttk.Frame(self.nb, padding=6)
        self.nb.add(f, text="Proyectos")
        self.tv_p = ttk.Treeview(f, columns=("fase", "estado", "act"), show="tree headings", height=10)
        for col, txt, w in (("#0", "Proyecto", 170), ("fase", "Fase", 80), ("estado", "Estado", 90),
                            ("act", "Actualizado", 90)):
            self.tv_p.heading(col, text=txt)
            self.tv_p.column(col, width=self.px(w))
        self.tv_p.pack(fill="both", expand=True)
        self.tv_p.bind("<<TreeviewSelect>>", lambda e: self._detalle_proyecto())
        self.tv_p.bind("<Double-1>", lambda e: self._abrir_proyecto())
        self.lbl_det_p = self._etiqueta(f, text="", font=("Consolas", 9))
        self.lbl_det_p.pack(fill="x", pady=4)
        botones = ttk.Frame(f)
        botones.pack(anchor="e")
        ttk.Button(botones, text="Abrir carpeta", command=self._abrir_proyecto).pack(side="left", padx=4)
        ttk.Button(botones, text="Copiar «retomar»", command=self._copiar_retomar).pack(side="left")

    def _pintar_proyectos(self, r):
        self.tv_p.delete(*self.tv_p.get_children())
        for i, p in enumerate(r["proyectos"]):
            self.tv_p.insert("", "end", iid=str(i), text=p["nombre"],
                             values=(p["fase_actual"], p["estado"], (p.get("actualizado") or "")[:10]))
        if not r["proyectos"]:
            self.lbl_det_p.config(text="No hay proyectos en runtimeVideosProjects/.")

    def _proyecto_sel(self):
        sel = self.tv_p.selection()
        return self.resultado["proyectos"][int(sel[0])] if sel and self.resultado else None

    def _detalle_proyecto(self):
        p = self._proyecto_sel()
        if not p:
            return
        if p["estado"] == "ILEGIBLE":
            self.lbl_det_p.config(text=f"No se pudo leer project.json: {p.get('motivo', '')}")
            return
        lineas = [p["project_id"]] + [f"{k:10} {v}" for k, v in p["fases"].items()]
        self.lbl_det_p.config(text="\n".join(lineas))

    def _abrir_proyecto(self):
        p = self._proyecto_sel()
        if p:
            os.startfile(p["carpeta"])

    def _copiar_retomar(self):
        p = self._proyecto_sel()
        if not p:
            return
        self.clipboard_clear()
        self.clipboard_append(f"retoma el proyecto {p['project_id']} de RuntimeVideos")
        self.estado.config(text="Copiado: pégalo en tu agente de IA para retomar el proyecto.")

    # ------------------------------------------------------------------ Ubicaciones
    def _tab_ubicaciones(self):
        f = ttk.Frame(self.nb, padding=6)
        self.nb.add(f, text="Ubicaciones")
        self._etiqueta(f, foreground="#475467", text=(
            "Datos locales de este equipo. Ninguna de estas carpetas se sube a git.")).pack(fill="x")
        self.tv_u = ttk.Treeview(f, columns=("tam", "ruta"), show="tree headings", height=9)
        for col, txt, w in (("#0", "Qué es", 200), ("tam", "Tamaño", 70), ("ruta", "Ruta", 170)):
            self.tv_u.heading(col, text=txt)
            self.tv_u.column(col, width=self.px(w))
        self.tv_u.pack(fill="both", expand=True, pady=4)
        self.tv_u.bind("<Double-1>", lambda e: self._abrir_ubicacion())
        botones = ttk.Frame(f)
        botones.pack(anchor="e")
        ttk.Button(botones, text="Abrir el repositorio",
                   command=lambda: os.startfile(credenciales.RAIZ)).pack(side="left", padx=4)
        ttk.Button(botones, text="Abrir", command=self._abrir_ubicacion).pack(side="left")

    def _pintar_ubicaciones(self, r):
        self.tv_u.delete(*self.tv_u.get_children())
        for u in r["ubicaciones"]:
            self.tv_u.insert("", "end", iid=u["id"], text=u["nombre"],
                             values=(_mb(u["bytes"]) if u["existe"] else "no existe", u["ruta"]))

    def _abrir_ubicacion(self):
        sel = self.tv_u.selection()
        if not sel or not self.resultado:
            return
        u = next(x for x in self.resultado["ubicaciones"] if x["id"] == sel[0])
        if u["existe"]:
            os.startfile(u["ruta_absoluta"])
        else:
            messagebox.showinfo("Ubicaciones", f"{u['ruta']} todavía no existe en este equipo.", parent=self)


def main():
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # texto nítido en pantallas con escala
        except (AttributeError, OSError):
            pass
    Panel().mainloop()


if __name__ == "__main__":
    main()
