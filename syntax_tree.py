# syntax_tree.py
# Definisi node-node kanggo Abstract Syntax Tree (Wit Sintaksis) basa JawaLang.
# Saben kelas nggambarake siji wujud instruksi utawa ekspresi.

class Node:
    """Kelas dasar kanggo kabeh node ing syntax tree."""
    pass


# ---------- Program & Statement ----------

class Program(Node):
    """Pucuk/wit utama: kumpulan kabeh statement ing program."""
    def __init__(self, statements):
        self.statements = statements

    def __repr__(self):
        return f"Program({self.statements!r})"


class VarDecl(Node):
    """Deklarasi variabel anyar: gawe nama = ekspresi"""
    def __init__(self, name, expr, line=None):
        self.name = name
        self.expr = expr
        self.line = line

    def __repr__(self):
        return f"VarDecl({self.name} = {self.expr!r})"


class Assign(Node):
    """Ngubah isi variabel sing wis ana: nama = ekspresi"""
    def __init__(self, name, expr, line=None):
        self.name = name
        self.expr = expr
        self.line = line

    def __repr__(self):
        return f"Assign({self.name} = {self.expr!r})"


class Print(Node):
    """tulis ekspresi"""
    def __init__(self, expr, line=None):
        self.expr = expr
        self.line = line

    def __repr__(self):
        return f"Print({self.expr!r})"


class If(Node):
    """yen kondisi mangkene ... liyane ... wis"""
    def __init__(self, condition, then_block, else_block=None, line=None):
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block
        self.line = line

    def __repr__(self):
        return f"If({self.condition!r}, {self.then_block!r}, {self.else_block!r})"


class While(Node):
    """nalika kondisi mangkene ... wis"""
    def __init__(self, condition, body, line=None):
        self.condition = condition
        self.body = body
        self.line = line

    def __repr__(self):
        return f"While({self.condition!r}, {self.body!r})"


class For(Node):
    """kanggo var = wiwitan tekan pungkasan mangkene ... wis"""
    def __init__(self, var_name, start_expr, end_expr, body, line=None):
        self.var_name = var_name
        self.start_expr = start_expr
        self.end_expr = end_expr
        self.body = body
        self.line = line

    def __repr__(self):
        return f"For({self.var_name}, {self.start_expr!r}, {self.end_expr!r}, {self.body!r})"


# ---------- Ekspresi ----------

class BinOp(Node):
    """Operasi binar: kiwa OP tengen, contoh: a + b, a lan b, a == b"""
    def __init__(self, op, left, right, line=None):
        self.op = op
        self.left = left
        self.right = right
        self.line = line

    def __repr__(self):
        return f"BinOp({self.op}, {self.left!r}, {self.right!r})"


class UnaryOp(Node):
    """Operasi unar: -x, ora x"""
    def __init__(self, op, expr, line=None):
        self.op = op
        self.expr = expr
        self.line = line

    def __repr__(self):
        return f"UnaryOp({self.op}, {self.expr!r})"


class Number(Node):
    def __init__(self, value, line=None):
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Number({self.value})"


class String(Node):
    def __init__(self, value, line=None):
        self.value = value
        self.line = line

    def __repr__(self):
        return f"String({self.value!r})"


class Bool(Node):
    def __init__(self, value, line=None):
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Bool({self.value})"


class Var(Node):
    """Referensi nilai variabel"""
    def __init__(self, name, line=None):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Var({self.name})"
