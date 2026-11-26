#!/usr/bin/env python3
"""
Hack assembler  (Nand to Tetris capstone, Part B)

Usage:   python assembler.py  Prog.asm            -> writes Prog.hack
         python assembler.py  Prog.asm  out.hack  -> writes out.hack

Pass 1 : remove comments/blank lines, record where each (LABEL) points.
Pass 2 : translate every instruction to 16 bits; new variables get RAM 16, 17, ...
"""
import re
import sys
import os

# ------------------------------------------------------------------
K = 31                      # <-- CHANGE: last two digits of YOUR roll number
FEATURE = K % 3             # 0 = symbols.txt, 1 = error messages, 2 = duplicate-label warning
# ------------------------------------------------------------------

COMP = {
    # a = 0
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', '!D': '0001101', '!A': '0110001',
    '-D': '0001111', '-A': '0110011', 'D+1': '0011111', 'A+1': '0110111',
    'D-1': '0001110', 'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011',
    'A-D': '0000111', 'D&A': '0000000', 'D|A': '0010101',
    # a = 1  (same operations on M instead of A)
    'M': '1110000', '!M': '1110001', '-M': '1110011', 'M+1': '1110111',
    'M-1': '1110010', 'D+M': '1000010', 'D-M': '1010011', 'M-D': '1000111',
    'D&M': '1000000', 'D|M': '1010101',
}
# commutative spellings that the official assembler also accepts
COMP.update({'A+D': COMP['D+A'], 'A&D': COMP['D&A'], 'A|D': COMP['D|A'],
             'M+D': COMP['D+M'], 'M&D': COMP['D&M'], 'M|D': COMP['D|M']})

JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}

PREDEFINED = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
              'SCREEN': 16384, 'KBD': 24576}
PREDEFINED.update({'R%d' % i: i for i in range(16)})

SYMBOL_RE = re.compile(r'^[A-Za-z_.$:][A-Za-z0-9_.$:]*$')


class AsmError(Exception):
    pass


def clean(line):
    """Remove comment and ALL whitespace."""
    return ''.join(line.split('//')[0].split())


def dest_bits(dest):
    if len(set(dest)) != len(dest) or not set(dest) <= set('AMD'):
        raise AsmError("invalid destination '%s'" % dest)
    return ('1' if 'A' in dest else '0') + \
           ('1' if 'D' in dest else '0') + \
           ('1' if 'M' in dest else '0')


def c_instruction(text):
    dest, jump, rest = '', '', text
    if '=' in rest:
        dest, rest = rest.split('=', 1)
    if ';' in rest:
        rest, jump = rest.split(';', 1)
    comp = rest
    if comp not in COMP:
        raise AsmError("invalid instruction '%s'" % text)
    if jump not in JUMP:
        raise AsmError("invalid jump '%s'" % jump)
    return '111' + COMP[comp] + dest_bits(dest) + JUMP[jump]


def a_instruction(text, symbols, new_vars, next_var):
    name = text[1:]
    if name == '':
        raise AsmError("empty A-instruction '@'")
    if name.isdigit():
        value = int(name)
        if value > 32767:
            raise AsmError("number %d too large (max 32767)" % value)
    else:
        if not SYMBOL_RE.match(name):
            raise AsmError("invalid symbol name '%s'" % name)
        if name not in symbols:
            symbols[name] = next_var[0]
            new_vars[name] = next_var[0]
            next_var[0] += 1
        value = symbols[name]
    return format(value, '016b')


def assemble(path):
    errors = []
    warnings = []

    # ---------------- first reading ----------------
    program = []                  # (source line number, cleaned text)
    symbols = dict(PREDEFINED)
    labels = {}                   # user labels  -> ROM address
    label_line = {}
    rom = 0
    with open(path) as f:
        for no, raw in enumerate(f, 1):
            t = clean(raw)
            if not t:
                continue
            if t.startswith('('):
                if not t.endswith(')') or len(t) < 3 or not SYMBOL_RE.match(t[1:-1]):
                    errors.append((no, "invalid label '%s'" % t))
                    continue
                name = t[1:-1]
                if name in label_line:
                    warnings.append("Warning: label '%s' on line %d is already defined on line %d"
                                    % (name, no, label_line[name]))
                    continue                     # keep the first definition
                label_line[name] = no
                labels[name] = rom
                symbols[name] = rom
            else:
                program.append((no, t))
                rom += 1

    # ---------------- second reading ----------------
    out_lines = []
    new_vars = {}
    next_var = [16]
    for no, t in program:
        try:
            if t.startswith('@'):
                out_lines.append(a_instruction(t, symbols, new_vars, next_var))
            else:
                out_lines.append(c_instruction(t))
        except AsmError as e:
            errors.append((no, str(e)))
    return out_lines, labels, new_vars, errors, warnings


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py Prog.asm [out.hack]")
        sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + '.hack'

    try:
        out, labels, variables, errors, warnings = assemble(src)
    except FileNotFoundError:
        print("File not found: %s" % src)
        sys.exit(1)

    # ---- extra feature, chosen by K mod 3 ----
    if FEATURE == 2:                                   # duplicate-label warning
        for w in warnings:
            print(w)

    if errors:
        if FEATURE == 1:                               # clear message with line number
            for no, msg in errors:
                print("Line %d: %s" % (no, msg))
        else:
            print("Assembly failed: %s" % errors[0][1])
        sys.exit(1)

    with open(dst, 'w') as f:
        f.write('\n'.join(out) + '\n')
    print("Wrote %d instructions to %s" % (len(out), dst))

    if FEATURE == 0:                                   # symbols.txt
        sym_path = os.path.join(os.path.dirname(os.path.abspath(dst)), 'symbols.txt')
        with open(sym_path, 'w') as f:
            f.write("# Labels\n")
            for name, addr in labels.items():
                f.write("%s = %d\n" % (name, addr))
            f.write("# Variables\n")
            for name, addr in variables.items():
                f.write("%s = %d\n" % (name, addr))
        print("Symbols saved to %s" % sym_path)


if __name__ == '__main__':
    main()
