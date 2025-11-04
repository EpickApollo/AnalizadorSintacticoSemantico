import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Importamos las funciones de análisis de los archivos modulares
from lexer import analyze_lexically 
from parser import analyze_syntactically

class LexerApp:
    def __init__(self, master):
        self.master = master
        master.title("Analizador de Compiladores (Lex-Syn-Sem)")
        self.setup_ui()

    def setup_ui(self):
        # ... (Configuración de estilos y Frame principal - similar al anterior) ...
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview.Heading", background="#333", foreground="white", font=('Arial', 10, 'bold'))
        style.configure("Treeview", background="#222", foreground="white", fieldbackground="#222")
        self.master.configure(bg='#222')

        main_frame = tk.Frame(self.master, bg='#222')
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # --- Panel Izquierdo: Editor de Código ---
        code_frame = tk.Frame(main_frame, bg='#333')
        code_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        tk.Label(code_frame, text="CÓDIGO DE ENTRADA", bg="#333", fg="white", font=('Arial', 12)).pack(pady=5)
        self.code_text = tk.Text(code_frame, bg='#1e1e1e', fg='lightgray', insertbackground='white', font=('Consolas', 12))
        self.code_text.pack(fill='both', expand=True)

        # Botones de control
        button_frame = tk.Frame(code_frame, bg='#333')
        button_frame.pack(fill='x', pady=5)
        tk.Button(button_frame, text="Cargar Archivo", command=self.load_file, bg="#4CAF50", fg="white").pack(side='left', padx=5, pady=5)
        tk.Button(button_frame, text="Analizar TODO", command=self.run_full_analysis, bg="#2196F3", fg="white").pack(side='left', padx=5, pady=5)
        tk.Button(button_frame, text="Limpiar Resultados", command=self.clear_results, bg="#F44336", fg="white").pack(side='right', padx=5, pady=5)
        
        # --- Panel Central/Derecho: Resultados (usamos Notebook para pestañas) ---
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(side='right', fill='both', expand=True, padx=5, pady=5)

        # 1. Pestaña de Análisis Léxico (Tabla)
        self.lexer_frame = tk.Frame(self.notebook, bg='#333')
        self.notebook.add(self.lexer_frame, text="1. Análisis Léxico (Tokens)")
        self.setup_lexer_table(self.lexer_frame)

        # 2. Pestaña de Análisis Sintáctico/Semántico (Log)
        self.parser_frame = tk.Frame(self.notebook, bg='#333')
        self.notebook.add(self.parser_frame, text="2. Análisis Sintáctico y Semántico")
        self.setup_parser_log(self.parser_frame)
        
    def setup_lexer_table(self, parent_frame):
        # ... (Configuración de la tabla de tokens 'self.tree' - similar al código anterior) ...
        columns = ('line', 'column', 'token', 'value', 'category', 'length')
        self.tree_lexer = ttk.Treeview(parent_frame, columns=columns, show='headings')
        self.tree_lexer.pack(fill='both', expand=True)

        self.tree_lexer.heading('line', text='Línea')
        self.tree_lexer.heading('column', text='Columna')
        self.tree_lexer.heading('token', text='Token ▲')
        self.tree_lexer.heading('value', text='Valor')
        self.tree_lexer.heading('category', text='Categoría')
        self.tree_lexer.heading('length', text='Longitud')
        for col in columns:
             self.tree_lexer.column(col, width=80, anchor='center')
        self.tree_lexer.tag_configure('error', background='#F44336', foreground='white')


    def setup_parser_log(self, parent_frame):
        # Área de texto para mostrar errores sintácticos y logs semánticos
        tk.Label(parent_frame, text="LOG DE SINTAXIS Y SEMÁNTICA", bg="#333", fg="white", font=('Arial', 12)).pack(pady=5)
        self.log_text = tk.Text(parent_frame, bg='#1e1e1e', fg='lightgray', insertbackground='white', font=('Consolas', 10), height=15)
        self.log_text.pack(fill='x', padx=5)
        
        tk.Label(parent_frame, text="TABLA DE SÍMBOLOS (Variables)", bg="#333", fg="white", font=('Arial', 12)).pack(pady=5)
        
        # Tabla para la Tabla de Símbolos
        self.tree_symbols = ttk.Treeview(parent_frame, columns=('var', 'value'), show='headings')
        self.tree_symbols.heading('var', text='Variable (ID)')
        self.tree_symbols.heading('value', text='Valor/Tipo')
        self.tree_symbols.column('var', width=100, anchor='center')
        self.tree_symbols.column('value', width=100, anchor='center')
        self.tree_symbols.pack(fill='both', expand=True, padx=5, pady=5)


    def clear_results(self):
        """Limpia ambas tablas y el log."""
        for item in self.tree_lexer.get_children():
            self.tree_lexer.delete(item)
        for item in self.tree_symbols.get_children():
            self.tree_symbols.delete(item)
        self.log_text.delete(1.0, tk.END)

    def load_file(self):
        # ... (Función para cargar archivo - similar al código anterior) ...
        filepath = filedialog.askopenfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not filepath: return
        
        self.code_text.delete(1.0, tk.END)
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                self.code_text.insert(tk.END, file.read())
            self.master.title(f"Analizador de Compiladores - {filepath.split('/')[-1]}")
            self.clear_results()
        except Exception as e:
            messagebox.showerror("Error de Lectura", f"No se pudo leer el archivo: {e}")

    def run_full_analysis(self):
        """Ejecuta el análisis léxico y luego el sintáctico/semántico."""
        self.clear_results()
        code = self.code_text.get(1.0, tk.END)

        # 1. ANÁLISIS LÉXICO
        lexer_results = analyze_lexically(code)
        for result in lexer_results:
            tag = 'error' if result['token'] == 'ERROR_LEXICO' else ''
            self.tree_lexer.insert('', tk.END, values=(result['line'], result['column'], result['token'], 
                                                       result['value'], result['category'], result['length']), 
                                    tags=(tag,))

        # Si hay errores léxicos, el parser probablemente fallará, pero lo ejecutamos igual.
        if any(r['token'] == 'ERROR_LEXICO' for r in lexer_results):
            self.log_text.insert(tk.END, "⚠️ Advertencia: Errores léxicos detectados. El análisis sintáctico podría ser erróneo.\n\n")


        # 2. ANÁLISIS SINTÁCTICO Y SEMÁNTICO
        parser_output = analyze_syntactically(code)
        
        # 2a. Reporte de error Sintáctico
        if parser_output['syntax_error']:
            self.log_text.insert(tk.END, f"{parser_output['syntax_error']}\n", 'syntax_error')
            self.log_text.tag_config('syntax_error', foreground='#F44336')
        
        # 2b. Log Semántico (Asignaciones, Errores Semánticos, Prints)
        for entry in parser_output['semantic_log']:
            color_tag = 'sem_ok'
            if 'ERROR' in entry: color_tag = 'sem_error'
            elif 'ADVERTENCIA' in entry: color_tag = 'sem_warn'
                
            self.log_text.insert(tk.END, f"{entry}\n", color_tag)
            
        self.log_text.tag_config('sem_error', foreground='#F44336')
        self.log_text.tag_config('sem_warn', foreground='#FFC107')
        self.log_text.tag_config('sem_ok', foreground='#90EE90')


        # 2c. Tabla de Símbolos
        for var, value in parser_output['symbol_table'].items():
            self.tree_symbols.insert('', tk.END, values=(var, value))

        # Cambiar a la pestaña de resultados semánticos automáticamente
        self.notebook.select(1) 


# -------------------------- INICIO DE LA APLICACIÓN --------------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = LexerApp(root)
    root.geometry("1200x700") 
    root.mainloop()