import ply.lex as lex

# ----------------- PARTE 1: DEFINICIÓN DE TOKENS -----------------

reserved = {
    'var': 'VAR',
    'if': 'IF',
    'else': 'ELSE',
    'print': 'PRINT'
}

tokens = [
    'ID', 'NUMBER',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'EQUALS',
    'LPAREN', 'RPAREN', 'SEMI', 
    'OP_MAYOR', 'OP_MENOR', 'OP_IGUALDAD'
] + list(reserved.values())

# ----------------- PARTE 2: EXPRESIONES REGULARES -----------------

t_PLUS      = r'\+'
t_MINUS     = r'-'
t_TIMES     = r'\*'
t_DIVIDE    = r'/'
t_EQUALS    = r'='
t_OP_MAYOR  = r'>'
t_OP_MENOR  = r'<'
t_OP_IGUALDAD = r'=='
t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_SEMI      = r';' 
t_ignore    = ' \t'

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# ----------------- PARTE 3: MANEJO DE ERRORES Y UTILIDADES -----------------

def find_column(input_str, token):
    last_newline = input_str.rfind('\n', 0, token.lexpos)
    if last_newline < 0:
        last_newline = 0
    return (token.lexpos - last_newline) + 1

# 🟢 CORRECCIÓN CLAVE: Almacenar los errores en una lista.
def t_error(t):
    # Inicializa la lista si no existe
    if not hasattr(t.lexer, 'error_tokens'):
        t.lexer.error_tokens = []
        
    t.lexer.error_tokens.append({
        'line': t.lexer.lineno,
        'column': find_column(t.lexer.lexdata, t),
        'token': 'ERROR_LEXICO',
        'value': t.value[0],
        'category': 'Error Léxico',
        'length': 1
    })
    t.lexer.skip(1)

# ----------------- PARTE 4: FUNCIÓN DE ANÁLISIS PRINCIPAL -----------------

def analyze_lexically(code):
    """Ejecuta el lexer y retorna la lista de tokens para la tabla."""
    lexer = lex.lex()
    lexer.input(code)
    
    # Reiniciar la lista de errores del lexer antes de cada análisis
    lexer.error_tokens = []
    
    token_results = []
    
    while True:
        tok = lexer.token()
        if not tok:
            break
            
        category = 'Palabra Reservada' if tok.type in reserved.values() else \
                   'Operador' if tok.type.startswith(('OP_', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'EQUALS')) else \
                   'Identificador' if tok.type == 'ID' else \
                   'Número' if tok.type == 'NUMBER' else 'Símbolo'

        token_results.append({
            'line': tok.lineno,
            'column': find_column(lexer.lexdata, tok),
            'token': tok.type,
            'value': tok.value,
            'category': category,
            'length': len(str(tok.value))
        })
        
    # 🟢 CORRECCIÓN CLAVE: Extender los resultados con la lista completa de errores.
    # Usamos try/except o un chequeo de 'hasattr' por si acaso, aunque ya lo inicializamos.
    if hasattr(lexer, 'error_tokens'):
        token_results.extend(lexer.error_tokens)

    return token_results