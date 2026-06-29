# lexer.py
# Tokenizer / pemecah teks dadi token kanggo basa "JawaLang" (Jawa Semarangan)

KEYWORDS = {
    "gawe": "GAWE",       # deklarasi variabel  -> "gawe x = 5"
    "tulis": "TULIS",     # cetak / print        -> "tulis x"
    "yen": "YEN",         # if                   -> "yen kondisi mangkene"
    "liyane": "LIYANE",   # else                 -> "liyane"
    "nalika": "NALIKA",   # while                -> "nalika kondisi mangkene"
    "kanggo": "KANGGO",   # for                  -> "kanggo i = 0 tekan 10 mangkene"
    "tekan": "TEKAN",     # "sampai" (batas for)
    "mangkene": "MANGKENE",  # "begin" / "maka"  -> mbukak blok statement
    "wis": "WIS",         # "selesai" / "end"    -> nutup blok statement
    "bener": "BENER",     # true
    "salah": "SALAH",     # false
    "lan": "LAN",         # and
    "utawa": "UTAWA",     # or
    "ora": "ORA",         # not
}

SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "(": "LPAREN",
    ")": "RPAREN",
}


class Token:
    __slots__ = ("type", "value", "line")

    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line={self.line})"


class LexerError(Exception):
    def __init__(self, message, line):
        super().__init__(f"[Baris {line}] Kesalahan leksikal: {message}")
        self.line = line


class Lexer:
    """Ngubah kode sumber (teks) dadi deretan Token."""

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.length = len(source)

    def error(self, msg):
        raise LexerError(msg, self.line)

    def peek(self, offset=0):
        idx = self.pos + offset
        if idx >= self.length:
            return None
        return self.source[idx]

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
        return ch

    def tokenize(self):
        tokens = []
        while self.pos < self.length:
            ch = self.peek()

            # spasi/tab dilewati, newline jadi token statement-separator
            if ch in (" ", "\t", "\r"):
                self.advance()
                continue

            if ch == "\n":
                self.advance()
                tokens.append(Token("NEWLINE", "\n", self.line))
                continue

            # komentar pakai '#' nganti pungkasan baris
            if ch == "#":
                while self.peek() is not None and self.peek() != "\n":
                    self.advance()
                continue

            # angka (integer / float)
            if ch.isdigit():
                tokens.append(self._read_number())
                continue

            # string nganggo " utawa '
            if ch in ("'", '"'):
                tokens.append(self._read_string(ch))
                continue

            # identifier / keyword
            if ch.isalpha() or ch == "_":
                tokens.append(self._read_identifier())
                continue

            # operator perbandingan lan assignment
            if ch == "=":
                if self.peek(1) == "=":
                    self.advance(); self.advance()
                    tokens.append(Token("EQ", "==", self.line))
                else:
                    self.advance()
                    tokens.append(Token("ASSIGN", "=", self.line))
                continue

            if ch == "!":
                if self.peek(1) == "=":
                    self.advance(); self.advance()
                    tokens.append(Token("NEQ", "!=", self.line))
                    continue
                self.error(f"Karakter ora dikenal: '{ch}'")

            if ch == "<":
                if self.peek(1) == "=":
                    self.advance(); self.advance()
                    tokens.append(Token("LE", "<=", self.line))
                else:
                    self.advance()
                    tokens.append(Token("LT", "<", self.line))
                continue

            if ch == ">":
                if self.peek(1) == "=":
                    self.advance(); self.advance()
                    tokens.append(Token("GE", ">=", self.line))
                else:
                    self.advance()
                    tokens.append(Token("GT", ">", self.line))
                continue

            if ch in SINGLE_CHAR_TOKENS:
                self.advance()
                tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, self.line))
                continue

            self.error(f"Karakter ora dikenal: '{ch}'")

        tokens.append(Token("EOF", None, self.line))
        return tokens

    def _read_number(self):
        start_line = self.line
        start = self.pos
        is_float = False
        while self.peek() is not None and self.peek().isdigit():
            self.advance()
        if self.peek() == "." and self.peek(1) is not None and self.peek(1).isdigit():
            is_float = True
            self.advance()
            while self.peek() is not None and self.peek().isdigit():
                self.advance()
        text = self.source[start:self.pos]
        value = float(text) if is_float else int(text)
        return Token("NUMBER", value, start_line)

    def _read_string(self, quote):
        start_line = self.line
        self.advance()  # lewati tanda kutip pembuka
        chars = []
        while True:
            ch = self.peek()
            if ch is None:
                self.error("String ora ditutup (kurang tanda kutip)")
            if ch == quote:
                self.advance()
                break
            if ch == "\\" and self.peek(1) is not None:
                self.advance()
                esc = self.advance()
                mapping = {"n": "\n", "t": "\t", '"': '"', "'": "'", "\\": "\\"}
                chars.append(mapping.get(esc, esc))
                continue
            chars.append(self.advance())
        return Token("STRING", "".join(chars), start_line)

    def _read_identifier(self):
        start_line = self.line
        start = self.pos
        while self.peek() is not None and (self.peek().isalnum() or self.peek() == "_"):
            self.advance()
        text = self.source[start:self.pos]
        ttype = KEYWORDS.get(text, "IDENT")
        return Token(ttype, text, start_line)
