import ply.yacc as yacc
# Importa los tokens desde el lexer para que yacc pueda usarlos
from lexer import tokens 
# 🟢 CORRECCIÓN: Importar la instancia global de la tabla.
from symbol_table import global_symbol_table 

# --- Almacenamiento Semántico (Logs y Estado) ---
# La tabla de símbolos se maneja a través del objeto importado.
semantic_log = [] # Para registrar asignaciones, impresiones y errores semánticos
syntax_error_info = None

def log_semantic(message):
    semantic_log.append(message)

# ----------------- PARTE 1: REGLAS DEL PARSER -----------------

# Definición de la precedencia de operadores
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
    ('right', 'EQUALS'),
)

# Regla inicial: un programa es una secuencia de declaraciones
def p_program(p):
    '''
    program : statements
    '''
    p[0] = semantic_log

def p_statements_list(p):
    '''
    statements : statement
               | statements statement
    '''
    pass

# Regla para una declaración
def p_statement(p):
    '''
    statement : assignment_stmt SEMI
              | declaration_stmt SEMI
              | print_stmt SEMI
              | if_stmt
    '''
    pass

# Reglas para asignación y declaración
def p_declaration_stmt(p):
    'declaration_stmt : VAR ID EQUALS expression'
    var_name = p[2]
    value = p[4]
    
    # 🟢 CORRECCIÓN: Usar global_symbol_table.add_symbol
    if global_symbol_table.exists(var_name):
        log_semantic(f"⚠️ ADVERTENCIA SEMÁNTICA: Variable '{var_name}' ya declarada. Sobrescribiendo valor.")
    
    global_symbol_table.add_symbol(var_name, value)
    log_semantic(f"✅ DECLARACIÓN Y ASIGNACIÓN: '{var_name}' = {value} (Declarada)")

def p_assignment_stmt(p):
    'assignment_stmt : ID EQUALS expression'
    var_name = p[1]
    value = p[3]
    
    # 🟢 CORRECCIÓN: Usar global_symbol_table.exists
    if not global_symbol_table.exists(var_name):
        log_semantic(f"⚠️ ADVERTENCIA SEMÁNTICA: '{var_name}' asignada antes de ser declarada.")
    
    # 🟢 CORRECCIÓN: Usar global_symbol_table.add_symbol
    global_symbol_table.add_symbol(var_name, value)
    log_semantic(f"✅ ASIGNACIÓN: '{var_name}' = {value}")

# Regla para la impresión
def p_print_stmt(p):
    'print_stmt : PRINT LPAREN expression RPAREN'
    log_semantic(f"👉 OUTPUT (PRINT): {p[3]}")

# Regla para la estructura IF (solo sintaxis, sin bloques complejos)
def p_if_stmt(p):
    'if_stmt : IF LPAREN condition RPAREN statement'
    log_semantic(f"⚙️ ESTRUCTURA IF: Analizando condición {p[3]}")

# Reglas para la condición (solo igualdad/desigualdad simple)
def p_condition(p):
    '''
    condition : expression OP_IGUALDAD expression
              | expression OP_MAYOR expression
              | expression OP_MENOR expression
    '''
    p[0] = f"({p[1]} {p[2]} {p[3]})"

# Reglas para expresiones aritméticas
def p_expression_binop(p):
    '''
    expression : expression PLUS expression
               | expression MINUS expression
               | expression TIMES expression
               | expression DIVIDE expression
    '''
    try:
        if p[2] == '+': p[0] = p[1] + p[3]
        elif p[2] == '-': p[0] = p[1] - p[3]
        elif p[2] == '*': p[0] = p[1] * p[3]
        elif p[2] == '/':
            if p[3] == 0:
                log_semantic("❌ ERROR SEMÁNTICO: División por cero detectada.")
                p[0] = None
            else:
                p[0] = p[1] / p[3]
    except TypeError:
        p[0] = None

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

def p_expression_number(p):
    'expression : NUMBER'
    p[0] = p[1]

def p_expression_id(p):
    'expression : ID'
    var_name = p[1]
    
    # 🟢 CORRECCIÓN: Usar global_symbol_table.exists y get_value
    if global_symbol_table.exists(var_name):
        p[0] = global_symbol_table.get_value(var_name)
    else:
        log_semantic(f"❌ ERROR SEMÁNTICO: Variable '{var_name}' no definida o inicializada.")
        p[0] = None

# Manejo de errores sintácticos
def p_error(p):
    global syntax_error_info
    # Aseguramos que solo se registre el primer error sintáctico (si existe)
    if syntax_error_info is None:
        if p:
            syntax_error_info = f"❌ ERROR SINTÁCTICO: Token inesperado '{p.type}' ('{p.value}') en línea {p.lineno}."
        else:
            syntax_error_info = "❌ ERROR SINTÁCTICO: Fin de archivo inesperado (posiblemente falta ';')."

# ----------------- PARTE 2: FUNCIÓN DE ANÁLISIS PRINCIPAL -----------------

def analyze_syntactically(code):
    """
    Ejecuta el parser sobre el código y retorna los logs semánticos y la tabla de símbolos.
    """
    global semantic_log, syntax_error_info
    
    # Reiniciar estados globales antes de cada análisis
    # 🟢 CORRECCIÓN: global_symbol_table ya está accesible.
    global_symbol_table.clear() 
    semantic_log = []
    syntax_error_info = None
    
    parser = yacc.yacc()
    parser.parse(code) 
    
    return {
        'semantic_log': semantic_log,
        'symbol_table': global_symbol_table.get_all(), 
        'syntax_error': syntax_error_info
    }