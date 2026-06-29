#!/usr/bin/env python3
# main.py
# Entry point JawaLang - basa program cilik nganggo basa Jawa Semarangan.
#
# Cara nganggo:
#   python main.py program.jws        -> mlakokake file
#   python main.py                    -> mlebu mode interaktif (REPL)

import sys

from lexer import Lexer, LexerError
from parser import Parser, ParserError
from interpreter import Interpreter, JawaRuntimeError


def run_source(source: str, interpreter: Interpreter):
    try:
        tokens = Lexer(source).tokenize()
        program = Parser(tokens).parse()
        interpreter.run(program)
    except (LexerError, ParserError, JawaRuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)


def run_file(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: File ora ditemokake -> {path}", file=sys.stderr)
        sys.exit(1)

    interpreter = Interpreter()
    run_source(source, interpreter)


def run_repl():
    print("=== JawaLang (Jawa Semarangan) - mode interaktif ===")
    print("Ketik kode, banjur pencet Enter. Ketik 'metu' kanggo mungkasi.\n")
    interpreter = Interpreter()
    while True:
        try:
            line = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print("\nMatur nuwun, pamitan!")
            break
        if line.strip() in ("metu", "exit", "quit"):
            print("Matur nuwun, pamitan!")
            break
        if not line.strip():
            continue
        run_source(line + "\n", interpreter)


def main():
    if len(sys.argv) >= 2:
        run_file(sys.argv[1])
    else:
        run_repl()


if __name__ == "__main__":
    main()
