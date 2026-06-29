# parser.py
# Parser recursive-descent: ngubah deretan Token dadi syntax tree (AST)

from syntax_tree import (
    Program, VarDecl, Assign, Print, If, While, For,
    BinOp, UnaryOp, Number, String, Bool, Var,
)


class ParserError(Exception):
    def __init__(self, message, line):
        super().__init__(f"[Baris {line}] Kesalahan parsing: {message}")
        self.line = line


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ---------- piranti dhasar ----------

    def current(self):
        return self.tokens[self.pos]

    def peek_type(self):
        return self.current().type

    def advance(self):
        tok = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def check(self, *types):
        return self.peek_type() in types

    def match(self, *types):
        if self.check(*types):
            return self.advance()
        return None

    def expect(self, type_, msg=None):
        if self.check(type_):
            return self.advance()
        tok = self.current()
        raise ParserError(msg or f"Ngarepke {type_} nanging ketemu {tok.type} ({tok.value!r})", tok.line)

    def skip_newlines(self):
        while self.check("NEWLINE"):
            self.advance()

    # ---------- program & statement ----------

    def parse(self):
        statements = []
        self.skip_newlines()
        while not self.check("EOF"):
            statements.append(self.statement())
            self.skip_newlines()
        return Program(statements)

    def block_until(self, *enders):
        """Moco statement bola-bali nganti ketemu salah siji token 'enders'."""
        statements = []
        self.skip_newlines()
        while not self.check(*enders) and not self.check("EOF"):
            statements.append(self.statement())
            self.skip_newlines()
        return statements

    def statement(self):
        if self.check("GAWE"):
            return self.var_decl()
        if self.check("TULIS"):
            return self.print_stmt()
        if self.check("YEN"):
            return self.if_stmt()
        if self.check("NALIKA"):
            return self.while_stmt()
        if self.check("KANGGO"):
            return self.for_stmt()
        if self.check("IDENT") and self._next_is_assign():
            return self.assign_stmt()
        # statement ekspresi biasa (durung kapakai, tapi dibolehke)
        line = self.current().line
        expr = self.expression()
        self.end_of_statement()
        return expr

    def _next_is_assign(self):
        # Delengen token sakwise IDENT, yen '=' iku statement assign.
        nxt = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None
        return nxt is not None and nxt.type == "ASSIGN"

    def end_of_statement(self):
        if self.check("NEWLINE"):
            self.advance()
        elif self.check("EOF"):
            pass
        else:
            tok = self.current()
            raise ParserError(
                f"Ngarepke pungkasan baris, nanging ketemu {tok.type} ({tok.value!r})", tok.line
            )

    def var_decl(self):
        line = self.expect("GAWE").line
        name_tok = self.expect("IDENT", "Ngarepke jeneng variabel sakwise 'gawe'")
        self.expect("ASSIGN", "Ngarepke '=' sakwise jeneng variabel")
        expr = self.expression()
        self.end_of_statement()
        return VarDecl(name_tok.value, expr, line)

    def assign_stmt(self):
        name_tok = self.expect("IDENT")
        line = name_tok.line
        self.expect("ASSIGN")
        expr = self.expression()
        self.end_of_statement()
        return Assign(name_tok.value, expr, line)

    def print_stmt(self):
        line = self.expect("TULIS").line
        expr = self.expression()
        self.end_of_statement()
        return Print(expr, line)

    def if_stmt(self):
        line = self.expect("YEN").line
        cond = self.expression()
        self.expect("MANGKENE", "Ngarepke 'mangkene' sakwise kondisi 'yen'")
        self.end_of_statement()
        then_block = self.block_until("LIYANE", "WIS")
        else_block = None
        if self.match("LIYANE"):
            self.end_of_statement()
            else_block = self.block_until("WIS")
        self.expect("WIS", "Ngarepke 'wis' kanggo nutup blok 'yen'")
        self.end_of_statement()
        return If(cond, then_block, else_block, line)

    def while_stmt(self):
        line = self.expect("NALIKA").line
        cond = self.expression()
        self.expect("MANGKENE", "Ngarepke 'mangkene' sakwise kondisi 'nalika'")
        self.end_of_statement()
        body = self.block_until("WIS")
        self.expect("WIS", "Ngarepke 'wis' kanggo nutup blok 'nalika'")
        self.end_of_statement()
        return While(cond, body, line)

    def for_stmt(self):
        line = self.expect("KANGGO").line
        name_tok = self.expect("IDENT", "Ngarepke jeneng variabel sakwise 'kanggo'")
        self.expect("ASSIGN", "Ngarepke '=' sakwise jeneng variabel 'kanggo'")
        start_expr = self.expression()
        self.expect("TEKAN", "Ngarepke 'tekan' kanggo nemtokake watesan 'kanggo'")
        end_expr = self.expression()
        self.expect("MANGKENE", "Ngarepke 'mangkene' sakwise watesan 'kanggo'")
        self.end_of_statement()
        body = self.block_until("WIS")
        self.expect("WIS", "Ngarepke 'wis' kanggo nutup blok 'kanggo'")
        self.end_of_statement()
        return For(name_tok.value, start_expr, end_expr, body, line)

    # ---------- ekspresi (urutan prioritas saka cendhek ndhuwur menyang dhuwur) ----------

    def expression(self):
        return self.logic_or()

    def logic_or(self):
        node = self.logic_and()
        while self.check("UTAWA"):
            op = self.advance()
            right = self.logic_and()
            node = BinOp("utawa", node, right, op.line)
        return node

    def logic_and(self):
        node = self.equality()
        while self.check("LAN"):
            op = self.advance()
            right = self.equality()
            node = BinOp("lan", node, right, op.line)
        return node

    def equality(self):
        node = self.comparison()
        while self.check("EQ", "NEQ"):
            op = self.advance()
            right = self.comparison()
            node = BinOp(op.value, node, right, op.line)
        return node

    def comparison(self):
        node = self.term()
        while self.check("LT", "GT", "LE", "GE"):
            op = self.advance()
            right = self.term()
            node = BinOp(op.value, node, right, op.line)
        return node

    def term(self):
        node = self.factor()
        while self.check("PLUS", "MINUS"):
            op = self.advance()
            right = self.factor()
            node = BinOp(op.value, node, right, op.line)
        return node

    def factor(self):
        node = self.unary()
        while self.check("STAR", "SLASH"):
            op = self.advance()
            right = self.unary()
            node = BinOp(op.value, node, right, op.line)
        return node

    def unary(self):
        if self.check("MINUS"):
            op = self.advance()
            expr = self.unary()
            return UnaryOp("-", expr, op.line)
        if self.check("ORA"):
            op = self.advance()
            expr = self.unary()
            return UnaryOp("ora", expr, op.line)
        return self.primary()

    def primary(self):
        tok = self.current()

        if self.match("NUMBER"):
            return Number(tok.value, tok.line)

        if self.match("STRING"):
            return String(tok.value, tok.line)

        if self.match("BENER"):
            return Bool(True, tok.line)

        if self.match("SALAH"):
            return Bool(False, tok.line)

        if self.match("IDENT"):
            return Var(tok.value, tok.line)

        if self.match("LPAREN"):
            expr = self.expression()
            self.expect("RPAREN", "Ngarepke ')' kanggo nutup tanda kurung")
            return expr

        raise ParserError(f"Ekspresi ora dimangerteni: {tok.type} ({tok.value!r})", tok.line)
