# App: EPS "Salvando Vidas" – Fase 3 (Estructuras de datos)
# Autor: Erik Santiago Hernandez Casas
# Código: 1001059695

import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

# ----------------------------- Domain Models -----------------------------


class UserData:
    """Value object to hold user fields."""

    __slots__ = (
        "doc_type",
        "doc_number",
        "full_name",
        "age",
        "stratum",
        "care_type",
        "copay",
        "date_str",
    )

    def __init__(
        self,
        doc_type: str,
        doc_number: str,
        full_name: str,
        age: int,
        stratum: int,
        care_type: str,
        copay: int,
        date_str: str,
    ):
        self.doc_type = doc_type
        self.doc_number = doc_number
        self.full_name = full_name
        self.age = age
        self.stratum = stratum
        self.care_type = care_type
        self.copay = copay
        self.date_str = date_str

    def as_row(self):
        return (
            self.doc_type,
            self.doc_number,
            self.full_name,
            str(self.age),
            str(self.stratum),
            self.care_type,
            f"${self.copay:,}".replace(",", "."),
            self.date_str,
        )


class DataStructuresManager:
    """Holds in-memory structures: stack (list), queue (deque), list (list)."""

    def __init__(self):
        self.stack = []
        self.queue = deque()
        self.linear = []

    # --- Stack---
    def push_stack(self, item: UserData):
        self.stack.append(item)

    def pop_stack(self):
        if not self.stack:
            return None
        return self.stack.pop()

    # --- Queue---
    def enqueue(self, item: UserData):
        self.queue.append(item)

    def dequeue(self):
        if not self.queue:
            return None
        return self.queue.popleft()

    # --- List---
    def append_list(self, item: UserData):
        self.linear.append(item)

    def remove_from_list_by_doc(self, doc_number: str):
        for idx, item in enumerate(self.linear):
            if item.doc_number == doc_number:
                return self.linear.pop(idx)
        return None

    # --- Reports ---
    def report_stack_copay_sum(self) -> int:
        return sum(u.copay for u in self.stack)

    def report_queue_count(self) -> int:
        return len(self.queue)

    def report_list_age_avg(self) -> float:
        if not self.linear:
            return 0.0
        return sum(u.age for u in self.linear) / len(self.linear)


# ----------------------------- Business Rules -----------------------------

CARE_GENERAL = "Medicina general"
CARE_LAB = "Examen de laboratorio"


def calculate_copay(stratum: int, care_type: str) -> int:
    """Return copay according to problem tables."""
    if care_type == CARE_GENERAL:
        table = {1: 0, 2: 0, 3: 10000, 4: 15000, 5: 20000, 6: 30000}
        return table.get(stratum, 0)
    table = {1: 0, 2: 0, 3: 0, 4: 5000, 5: 10000, 6: 20000}
    return table.get(stratum, 0)


def only_letters(value: str) -> bool:
    return all(ch.isalpha() or ch.isspace() for ch in value)


def only_digits(value: str) -> bool:
    return value.isdigit()


# ----------------------------- GUI Components -----------------------------


class LoginWindow(tk.Toplevel):
    """Login UI with masked password, About, and Exit."""

    def __init__(self, master, on_success):
        super().__init__(master)
        self.title("Login - Salvando Vidas")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.exit_app)

        menubar = tk.Menu(self)
        helpmenu = tk.Menu(menubar, tearoff=0)
        helpmenu.add_command(label="Acerca de", command=self.show_about)
        menubar.add_cascade(label="Acerca de", menu=helpmenu)
        self.config(menu=menubar)

        container = ttk.Frame(self, padding=16)
        container.grid(row=0, column=0)

        ttk.Label(container, text="Ingrese la contraseña:").grid(
            row=0, column=0, sticky="w"
        )
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            container, textvariable=self.password_var, show="*"
        )
        self.password_entry.grid(row=1, column=0, sticky="ew", pady=(4, 8))
        self.password_entry.focus_set()

        btns = ttk.Frame(container)
        btns.grid(row=2, column=0, sticky="ew")
        btns.columnconfigure(0, weight=1)
        btns.columnconfigure(1, weight=1)

        self.login_btn = ttk.Button(
            btns, text="Ingresar", command=lambda: self.try_login(on_success)
        )
        self.login_btn.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.exit_btn = ttk.Button(btns, text="Salir", command=self.exit_app)
        self.exit_btn.grid(row=0, column=1, sticky="ew")

        self.bind("<Return>", lambda e: self.try_login(on_success))

    def try_login(self, on_success):
        if self.password_var.get().strip().lower() == "unad":
            on_success()
            self.destroy()
        else:
            messagebox.showerror(
                "Acceso denegado", "Contraseña incorrecta. Inténtelo de nuevo."
            )
            self.password_var.set("")
            self.password_entry.focus_set()

    def show_about(self):
        info = (
            "Aplicación: EPS Salvando Vidas\n"
            "Curso: Estructura de Datos\n"
            "Estudiante: Erik Santiago Hernandez Casas\n"
            "Código: 1001059695\n"
            "Grupo: 301305_203\n"
        )
        messagebox.showinfo("Acerca de", info)

    def exit_app(self):
        self.master.destroy()


class MainWindow(ttk.Frame):
    """Main app form for registering users into stack/queue/list with reports."""

    def __init__(self, master):
        super().__init__(master, padding=12)
        self.master.title("EPS Salvando Vidas – Control de Usuarios")
        self.pack(fill="both", expand=True)

        self.ds = DataStructuresManager()
        self.create_widgets()

    # ------------- Layout & Widgets -------------
    def create_widgets(self):
        # Top form
        form = ttk.LabelFrame(self, text="Datos del usuario", padding=10)
        form.pack(fill="x", expand=False)

        self.doc_type_var = tk.StringVar(value="CC")
        ttk.Label(form, text="Tipo de identificación:").grid(
            row=0, column=0, sticky="w"
        )
        self.doc_type_cb = ttk.Combobox(
            form,
            textvariable=self.doc_type_var,
            state="readonly",
            values=["CC", "CE", "NUIP", "PAS"],
            width=8,
        )
        self.doc_type_cb.grid(row=1, column=0, sticky="w")

        self.doc_number_var = tk.StringVar()
        ttk.Label(form, text="Número de identificación:").grid(
            row=0, column=1, sticky="w", padx=(10, 0)
        )
        self.doc_number_entry = ttk.Entry(
            form, textvariable=self.doc_number_var, width=20
        )
        self.doc_number_entry.grid(row=1, column=1, sticky="w", padx=(10, 0))

        self.full_name_var = tk.StringVar()
        ttk.Label(form, text="Nombre completo:").grid(
            row=0, column=2, sticky="w", padx=(10, 0)
        )
        self.full_name_entry = ttk.Entry(
            form, textvariable=self.full_name_var, width=30
        )
        self.full_name_entry.grid(row=1, column=2, sticky="w", padx=(10, 0))

        self.age_var = tk.StringVar()
        ttk.Label(form, text="Edad:").grid(row=2, column=0, sticky="w", pady=(10, 0))
        self.age_entry = ttk.Entry(form, textvariable=self.age_var, width=8)
        self.age_entry.grid(row=3, column=0, sticky="w")

        self.stratum_var = tk.StringVar(value="1")
        ttk.Label(form, text="Estrato:").grid(
            row=2, column=1, sticky="w", padx=(10, 0), pady=(10, 0)
        )
        self.stratum_cb = ttk.Combobox(
            form,
            textvariable=self.stratum_var,
            state="readonly",
            values=["1", "2", "3", "4", "5", "6"],
            width=8,
        )
        self.stratum_cb.grid(row=3, column=1, sticky="w", padx=(10, 0))

        self.care_type_var = tk.StringVar(value=CARE_GENERAL)
        care_frame = ttk.LabelFrame(form, text="Tipo de atención", padding=6)
        care_frame.grid(
            row=2, column=2, rowspan=2, sticky="w", padx=(10, 0), pady=(6, 0)
        )
        ttk.Radiobutton(
            care_frame,
            text=CARE_GENERAL,
            value=CARE_GENERAL,
            variable=self.care_type_var,
            command=self.update_copay,
        ).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(
            care_frame,
            text=CARE_LAB,
            value=CARE_LAB,
            variable=self.care_type_var,
            command=self.update_copay,
        ).grid(row=1, column=0, sticky="w")

        date_frame = ttk.LabelFrame(
            form, text="Fecha de registro (dd/mm/aaaa)", padding=6
        )
        date_frame.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        self.day_var = tk.StringVar(value="01")
        self.month_var = tk.StringVar(value="01")
        self.year_var = tk.StringVar(value="2025")

        self.day_spin = tk.Spinbox(
            date_frame,
            from_=1,
            to=31,
            textvariable=self.day_var,
            width=4,
            format="%02.0f",
        )
        self.month_spin = tk.Spinbox(
            date_frame,
            from_=1,
            to=12,
            textvariable=self.month_var,
            width=4,
            format="%02.0f",
        )
        self.year_spin = tk.Spinbox(
            date_frame, from_=1900, to=2100, textvariable=self.year_var, width=6
        )
        ttk.Label(date_frame, text="Día").grid(row=0, column=0)
        self.day_spin.grid(row=1, column=0, padx=(0, 6))
        ttk.Label(date_frame, text="Mes").grid(row=0, column=1)
        self.month_spin.grid(row=1, column=1, padx=6)
        ttk.Label(date_frame, text="Año").grid(row=0, column=2)
        self.year_spin.grid(row=1, column=2, padx=(6, 0))

        self.copay_var = tk.StringVar(value="$0")
        ttk.Label(form, text="Valor del copago:").grid(
            row=4, column=2, sticky="w", padx=(10, 0), pady=(10, 0)
        )
        self.copay_entry = ttk.Entry(
            form, textvariable=self.copay_var, state="readonly", width=20
        )
        self.copay_entry.grid(row=5, column=2, sticky="w", padx=(10, 0))

        action_bar = ttk.Frame(self)
        action_bar.pack(fill="x", pady=(10, 6))

        ttk.Label(action_bar, text="Estructura:").pack(side="left")
        self.structure_var = tk.StringVar(value="Pila")
        self.structure_cb = ttk.Combobox(
            action_bar,
            textvariable=self.structure_var,
            state="readonly",
            values=["Pila", "Cola", "Lista"],
            width=10,
        )
        self.structure_cb.pack(side="left", padx=(6, 12))

        ttk.Label(action_bar, text="Reporte:").pack(side="left")
        self.report_var = tk.StringVar(value="")
        self.report_entry = ttk.Entry(
            action_bar, textvariable=self.report_var, state="readonly"
        )
        self.report_entry.pack(side="left", fill="x", expand=True, padx=(6, 12))

        self.register_btn = ttk.Button(
            action_bar, text="Registrar", command=self.register_user
        )
        self.register_btn.pack(side="left", padx=(0, 6))

        self.clear_btn = ttk.Button(action_bar, text="Limpiar", command=self.clear_form)
        self.clear_btn.pack(side="left", padx=(0, 6))

        self.exit_btn = ttk.Button(
            action_bar, text="Salir", command=self.master.destroy
        )
        self.exit_btn.pack(side="left")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.stack_tab = self.create_tab("Pila")
        self.queue_tab = self.create_tab("Cola")
        self.list_tab = self.create_tab("Lista", with_search=True)

        self.doc_number_entry.bind(
            "<FocusOut>", lambda e: self.sanitize_digits(self.doc_number_var)
        )
        self.age_entry.bind("<FocusOut>", lambda e: self.sanitize_digits(self.age_var))
        self.full_name_entry.bind(
            "<FocusOut>", lambda e: self.sanitize_letters(self.full_name_var)
        )
        self.stratum_cb.bind("<<ComboboxSelected>>", lambda e: self.update_copay())
        self.update_copay()

    def create_tab(self, title: str, with_search: bool = False):
        frame = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(frame, text=title)

        # Treeview
        columns = (
            "tipo",
            "doc",
            "nombre",
            "edad",
            "estrato",
            "atencion",
            "copago",
            "fecha",
        )
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        for col, hdr, w in (
            ("tipo", "Tipo", 80),
            ("doc", "Documento", 120),
            ("nombre", "Nombre", 180),
            ("edad", "Edad", 60),
            ("estrato", "Estrato", 70),
            ("atencion", "Atención", 150),
            ("copago", "Copago", 100),
            ("fecha", "Fecha", 100),
        ):
            tree.heading(col, text=hdr)
            tree.column(col, width=w, anchor="center")
        tree.pack(fill="both", expand=True)

        tab_bar = ttk.Frame(frame)
        tab_bar.pack(fill="x", pady=(6, 0))

        report_btn = ttk.Button(
            tab_bar, text="Reporte", command=lambda t=title: self.compute_tab_report(t)
        )
        report_btn.pack(side="left")

        delete_btn = ttk.Button(
            tab_bar,
            text="Eliminar",
            command=lambda t=title: self.delete_from_structure(t),
        )
        delete_btn.pack(side="left", padx=(6, 0))

        search_entry = None
        if with_search:
            ttk.Label(tab_bar, text="Buscador (Documento):").pack(
                side="left", padx=(12, 4)
            )
            search_var = tk.StringVar()
            search_entry = ttk.Entry(tab_bar, textvariable=search_var, width=18)
            search_entry.pack(side="left")

            # Save a hook for list deletion
            frame.search_var = search_var

        frame.tree = tree
        return frame

    # ------------- Helpers & Validation -------------
    def sanitize_digits(self, var: tk.StringVar):
        v = var.get().strip()
        if v and not only_digits(v):
            messagebox.showwarning("Validación", "Este campo solo acepta números.")
            var.set("".join(ch for ch in v if ch.isdigit()))

    def sanitize_letters(self, var: tk.StringVar):
        v = var.get().strip()
        if v and not only_letters(v):
            messagebox.showwarning(
                "Validación", "Este campo solo acepta letras y espacios."
            )
            var.set("".join(ch for ch in v if ch.isalpha() or ch.isspace()))

    def current_date_str(self) -> str:
        # produce dd/mm/aaaa
        try:
            d = int(self.day_var.get())
            m = int(self.month_var.get())
            y = int(self.year_var.get())
            # quick bounds (simple, no month-day validation needed for this task)
            d = max(1, min(31, d))
            m = max(1, min(12, m))
            y = max(1900, min(2100, y))
            return f"{d:02d}/{m:02d}/{y:04d}"
        except Exception:
            return "01/01/2025"

    def update_copay(self):
        try:
            s = int(self.stratum_var.get())
        except ValueError:
            s = 1
        care = self.care_type_var.get()
        copay = calculate_copay(s, care)
        self.copay_var.set(f"${copay:,}".replace(",", "."))

    # ------------- Register & Clear -------------
    def collect_form(self) -> UserData | None:
        # Validate required fields
        doc_type = self.doc_type_var.get().strip()
        doc_number = self.doc_number_var.get().strip()
        full_name = " ".join(self.full_name_var.get().split())
        age_txt = self.age_var.get().strip()
        stratum_txt = self.stratum_var.get().strip()
        care_type = self.care_type_var.get().strip()
        date_str = self.current_date_str()

        if not doc_number or not only_digits(doc_number):
            messagebox.showerror(
                "Validación", "El número de identificación es obligatorio y numérico."
            )
            return None
        if not full_name or not only_letters(full_name):
            messagebox.showerror(
                "Validación",
                "El nombre completo es obligatorio y solo debe contener letras.",
            )
            return None
        if not age_txt or not only_digits(age_txt):
            messagebox.showerror("Validación", "La edad es obligatoria y numérica.")
            return None

        age = int(age_txt)
        if age <= 0 or age > 120:
            messagebox.showerror("Validación", "La edad debe estar entre 1 y 120.")
            return None

        try:
            stratum = int(stratum_txt)
            if stratum < 1 or stratum > 6:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validación", "El estrato debe estar entre 1 y 6.")
            return None

        copay_int = calculate_copay(stratum, care_type)
        return UserData(
            doc_type,
            doc_number,
            full_name,
            age,
            stratum,
            care_type,
            copay_int,
            date_str,
        )

    def register_user(self):
        user = self.collect_form()
        if not user:
            return

        target = self.structure_var.get()
        if target == "Pila":
            self.ds.push_stack(user)
            self.insert_row(self.stack_tab.tree, user)
            # Switch to tab for visual feedback
            self.notebook.select(self.stack_tab)
        elif target == "Cola":
            self.ds.enqueue(user)
            self.insert_row(self.queue_tab.tree, user)
            self.notebook.select(self.queue_tab)
        else:
            # avoid duplicates by doc? not required, but reasonable
            self.ds.append_list(user)
            self.insert_row(self.list_tab.tree, user)
            self.notebook.select(self.list_tab)

        self.update_report_field_for(target)

    def insert_row(self, tree: ttk.Treeview, user: UserData):
        tree.insert("", tk.END, values=user.as_row())

    def clear_form(self):
        self.doc_type_var.set("CC")
        self.doc_number_var.set("")
        self.full_name_var.set("")
        self.age_var.set("")
        self.stratum_var.set("1")
        self.care_type_var.set(CARE_GENERAL)
        self.day_var.set("01")
        self.month_var.set("01")
        self.year_var.set("2025")
        self.update_copay()
        self.report_var.set("")

    # ------------- Reports -------------
    def update_report_field_for(self, structure_name: str):
        if structure_name == "Pila":
            total = self.ds.report_stack_copay_sum()
            self.report_var.set(
                f"Suma de copagos en pila: ${total:,}".replace(",", ".")
            )
        elif structure_name == "Cola":
            cnt = self.ds.report_queue_count()
            self.report_var.set(f"Cantidad de registros en cola: {cnt}")
        else:
            avg = self.ds.report_list_age_avg()
            self.report_var.set(f"Promedio de edades en lista: {avg:.2f}")

    def compute_tab_report(self, tab_title: str):
        self.update_report_field_for(tab_title)

    # ------------- Deletion -------------
    def delete_from_structure(self, tab_title: str):
        if tab_title == "Pila":
            if not self.ds.stack:
                messagebox.showinfo("Pila", "No hay registros para desapilar.")
                return
            if not messagebox.askyesno(
                "Confirmación", "¿Desea desapilar (eliminar el último) de la pila?"
            ):
                return
            removed = self.ds.pop_stack()
            # remove last row from tree
            last_id = self.get_last_item_id(self.stack_tab.tree)
            if last_id:
                self.stack_tab.tree.delete(last_id)
            messagebox.showinfo(
                "Pila", f"Se eliminó: {removed.full_name} ({removed.doc_number})"
            )
            self.update_report_field_for("Pila")

        elif tab_title == "Cola":
            if not self.ds.queue:
                messagebox.showinfo("Cola", "No hay registros para desencolar.")
                return
            if not messagebox.askyesno(
                "Confirmación", "¿Desea desencolar (eliminar el primero) de la cola?"
            ):
                return
            removed = self.ds.dequeue()
            # remove first row from tree
            first_id = self.get_first_item_id(self.queue_tab.tree)
            if first_id:
                self.queue_tab.tree.delete(first_id)
            messagebox.showinfo(
                "Cola", f"Se eliminó: {removed.full_name} ({removed.doc_number})"
            )
            self.update_report_field_for("Cola")

        else:  # Lista
            search_var = getattr(self.list_tab, "search_var", None)
            doc_to_find = search_var.get().strip() if search_var else ""
            if not doc_to_find:
                messagebox.showwarning(
                    "Lista",
                    "Para eliminar en la lista, digite primero el documento en el buscador.",
                )
                return
            if not messagebox.askyesno(
                "Confirmación",
                f"¿Eliminar de la lista el usuario con documento {doc_to_find}?",
            ):
                return
            removed = self.ds.remove_from_list_by_doc(doc_to_find)
            if not removed:
                messagebox.showinfo(
                    "Lista", "No se encontró un usuario con ese documento en la lista."
                )
                return
            # remove matching row in tree
            self.delete_row_by_doc(self.list_tab.tree, doc_to_find)
            messagebox.showinfo(
                "Lista", f"Se eliminó: {removed.full_name} ({removed.doc_number})"
            )
            self.update_report_field_for("Lista")

    def get_first_item_id(self, tree: ttk.Treeview):
        items = tree.get_children("")
        return items[0] if items else None

    def get_last_item_id(self, tree: ttk.Treeview):
        items = tree.get_children("")
        return items[-1] if items else None

    def delete_row_by_doc(self, tree: ttk.Treeview, doc_number: str):
        for iid in tree.get_children(""):
            vals = tree.item(iid, "values")
            if vals and len(vals) > 1 and vals[1] == doc_number:
                tree.delete(iid)
                return


# ----------------------------- Application Bootstrap -----------------------------


class EpsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self.login = LoginWindow(self, on_success=self.on_login_success)

    def on_login_success(self):
        self.deiconify()
        MainWindow(self)


def main():
    app = EpsApp()
    app.mainloop()


if __name__ == "__main__":
    main()
