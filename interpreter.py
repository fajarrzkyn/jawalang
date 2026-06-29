# interpreter.py
# Mlaku-ne (eksekusi) syntax tree sing wis digawe parser.

from syntax_tree import (
    Program, VarDecl, Assign, Print, If, While, For,
    BinOp, UnaryOp, Number, String, Bool, Var,
)


class JawaRuntimeError(Exception):
    def __init__(self, message, line=None):
        prefix = f"[Baris {line}] " if line is not None else ""
        super().__init__(f"{prefix}Kesalahan nalika mlaku: {message}")
        self.line = line


class Interpreter:
    def __init__(self):
        self.globals = {}

    def run(self, program: Program):
        for stmt in program.statements:
            self.execute(stmt)

    # ---------- eksekusi statement ----------

    def execute(self, node):
        if isinstance(node, VarDecl):
            self.globals[node.name] = self.evaluate(node.expr)
            return

        if isinstance(node, Assign):
            if node.name not in self.globals:
                raise JawaRuntimeError(
                    f"Variabel '{node.name}' durung dideklarasi (nganggo 'gawe')", node.line
                )
            self.globals[node.name] = self.evaluate(node.expr)
            return

        if isinstance(node, Print):
            value = self.evaluate(node.expr)
            print(self._to_display(value))
            return

        if isinstance(node, If):
            if self._truthy(self.evaluate(node.condition)):
                for s in node.then_block:
                    self.execute(s)
            elif node.else_block is not None:
                for s in node.else_block:
                    self.execute(s)
            return

        if isinstance(node, While):
            while self._truthy(self.evaluate(node.condition)):
                for s in node.body:
                    self.execute(s)
            return

        if isinstance(node, For):
            start = self.evaluate(node.start_expr)
            end = self.evaluate(node.end_expr)
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
                raise JawaRuntimeError("Watesan 'kanggo' kudu angka", node.line)
            i = start
            self.globals[node.var_name] = i
            step = 1 if end >= start else -1
            while (i <= end if step == 1 else i >= end):
                self.globals[node.var_name] = i
                for s in node.body:
                    self.execute(s)
                i += step
            return

        # Statement sing dhasare ekspresi (asile dibuang)
        self.evaluate(node)

    # ---------- evaluasi ekspresi ----------

    def evaluate(self, node):
        if isinstance(node, Number):
            return node.value
        if isinstance(node, String):
            return node.value
        if isinstance(node, Bool):
            return node.value
        if isinstance(node, Var):
            if node.name not in self.globals:
                raise JawaRuntimeError(f"Variabel '{node.name}' ora ditemokake", node.line)
            return self.globals[node.name]

        if isinstance(node, UnaryOp):
            val = self.evaluate(node.expr)
            if node.op == "-":
                return -val
            if node.op == "ora":
                return not self._truthy(val)
            raise JawaRuntimeError(f"Operator unar ora dimangerteni: {node.op}", node.line)

        if isinstance(node, BinOp):
            left = self.evaluate(node.left)

            # short-circuit kanggo lan/utawa
            if node.op == "lan":
                if not self._truthy(left):
                    return False
                return self._truthy(self.evaluate(node.right))
            if node.op == "utawa":
                if self._truthy(left):
                    return True
                return self._truthy(self.evaluate(node.right))

            right = self.evaluate(node.right)
            return self._apply_binop(node.op, left, right, node.line)

        raise JawaRuntimeError(f"Node ora dimangerteni: {node!r}")

    # ---------- piranti tulung ----------

    def _apply_binop(self, op, left, right, line):
        try:
            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                if right == 0:
                    raise JawaRuntimeError("Ora oleh dibagi nol", line)
                return left / right
            if op == "==":
                return left == right
            if op == "!=":
                return left != right
            if op == "<":
                return left < right
            if op == ">":
                return left > right
            if op == "<=":
                return left <= right
            if op == ">=":
                return left >= right
        except TypeError:
            raise JawaRuntimeError(
                f"Ora bisa nglakokake operator '{op}' antarane {left!r} lan {right!r}", line
            )
        raise JawaRuntimeError(f"Operator ora dimangerteni: {op}", line)

    def _truthy(self, value):
        if isinstance(value, bool):
            return value
        if value is None:
            return False
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return len(value) > 0
        return bool(value)

    def _to_display(self, value):
        if isinstance(value, bool):
            return "bener" if value else "salah"
        return value
