## symbol_table.py

class SymbolTable:
    """
    Gestiona la tabla de símbolos para el análisis semántico.
    """
    
    def __init__(self):
        # ✅ Correcto: Debe iniciar vacía.
        self._symbols = {} 
        
    def add_symbol(self, name, value=None):
        """Agrega o actualiza un símbolo en la tabla."""
        self._symbols[name] = value
        
    def get_value(self, name):
        """Retorna el valor de un símbolo. Retorna None si no existe."""
        return self._symbols.get(name)
        
    def exists(self, name):
        """Verifica si un símbolo existe en la tabla."""
        return name in self._symbols
        
    def clear(self):
        """Limpia la tabla para un nuevo análisis."""
        self._symbols = {}
        
    def get_all(self):
        """Retorna una copia de todos los símbolos para visualización."""
        return self._symbols.copy()

# Instancia global (vacía inicialmente)
global_symbol_table = SymbolTable()