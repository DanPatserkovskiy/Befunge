#!/usr/bin/env python3
# matrix_flow.py — динамический исполнитель потоковых схем
import sys
import argparse
import random
from collections import deque

GRID_W = 80
GRID_H = 25


class DataFeeder:
    def __init__(self, raw=b''):
        self.raw = raw
        self.cursor = 0
        self.token_queue = deque()
        self._load_tokens()

    def _load_tokens(self):
        text = self.raw.decode('utf-8', errors='replace')
        for token in text.strip().split():
            self.token_queue.append(token)

    def next_byte(self):
        if self.cursor >= len(self.raw):
            return None
        byte_val = self.raw[self.cursor:self.cursor + 1]
        self.cursor += 1
        return byte_val.decode('utf-8', errors='replace')

    def next_number(self):
        if self.token_queue:
            try:
                return int(self.token_queue.popleft())
            except ValueError:
                return None
        return None


def init_field(lines, cols=GRID_W, rows=GRID_H):
    matrix = [[' '] * cols for _ in range(rows)]
    for r_idx, line in enumerate(lines[:rows]):
        for c_idx, ch in enumerate(line.rstrip('\n')[:cols]):
            matrix[r_idx][c_idx] = ch
    return matrix


def create_extensions():
    exts = {}

    # 5 фигнерпринтов с той же функциональностью
    def ext_a(ctx, _):
        """Размер стека -> стек"""
        sz = len(ctx['stack_view']())
        ctx['add'](sz)

    def ext_b(ctx, _):
        """Сумма всех элементов -> стек (стек очищается)"""
        items = ctx['stack_view']()
        total = sum(items)
        while ctx['take']() != 0:
            pass
        ctx['add'](total)

    def ext_c(ctx, _):
        """Случайное 0-9"""
        ctx['add'](random.randint(0, 9))

    def ext_d(ctx, _):
        """Дублирование вершины"""
        if ctx['stack_view']():
            val = ctx['take']()
            ctx['add'](val)
            ctx['add'](val)

    def ext_e(ctx, _):
        """Пишет 'Hi' в вывод"""
        ctx['out'].write("Hi\n")
        ctx['out'].flush()

    # 5 новых фигнерпринтов
    def ext_f(ctx, _):
        """Возвращает ASCII код 'A'"""
        ctx['add'](65)

    def ext_g(ctx, _):
        """Инвертирует биты числа на вершине"""
        val = ctx['take']()
        ctx['add'](~val & 0xFF)

    def ext_h(ctx, _):
        """Меняет местами два верхних элемента"""
        a = ctx['take']()
        b = ctx['take']()
        ctx['add'](a)
        ctx['add'](b)

    def ext_i(ctx, _):
        """Увеличивает на 1 каждое число в стеке"""
        stack = ctx['stack_view']()
        while stack:
            ctx['take']()
        for v in stack:
            ctx['add'](v + 1)

    def ext_j(ctx, _):
        """Пишет текущие координаты в вывод"""
        x, y, dx, dy = ctx['loc']()
        ctx['out'].write(f"[{x},{y}] ")
        ctx['out'].flush()

    return {
        "EX0": ext_a, "EX1": ext_b, "EX2": ext_c, "EX3": ext_d, "EX4": ext_e,
        "EX5": ext_f, "EX6": ext_g, "EX7": ext_h, "EX8": ext_i, "EX9": ext_j
    }


def process_cmd(val, ctx):
    """Обработка одной команды"""
    x, y, dx, dy, stack, matrix, txt_mode, inp, out, fps = ctx

    cmd = matrix[y][x]

    if txt_mode and cmd != '"':
        stack.append(ord(cmd))
        return None

    res = None

    if cmd == ' ':
        pass
    elif cmd == '"':
        txt_mode = not txt_mode
    elif cmd.isdigit():
        stack.append(int(cmd))
    elif cmd == '+':
        a, b = stack.pop(), stack.pop()
        stack.append(b + a)
    elif cmd == '-':
        a, b = stack.pop(), stack.pop()
        stack.append(b - a)
    elif cmd == '*':
        a, b = stack.pop(), stack.pop()
        stack.append(b * a)
    elif cmd == '/':
        a, b = stack.pop(), stack.pop()
        stack.append(0 if a == 0 else b // a)
    elif cmd == '%':
        a, b = stack.pop(), stack.pop()
        stack.append(0 if a == 0 else b % a)
    elif cmd == '!':
        a = stack.pop()
        stack.append(0 if a else 1)
    elif cmd == '`':
        a, b = stack.pop(), stack.pop()
        stack.append(1 if b > a else 0)
    elif cmd == '>':
        dx, dy = 1, 0
    elif cmd == '<':
        dx, dy = -1, 0
    elif cmd == '^':
        dx, dy = 0, -1
    elif cmd == 'v':
        dx, dy = 0, 1
    elif cmd == '?':
        dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    elif cmd == '_':
        dx, dy = (1, 0) if stack.pop() == 0 else (-1, 0)
    elif cmd == '|':
        dx, dy = (0, 1) if stack.pop() == 0 else (0, -1)
    elif cmd == ':':
        a = stack.pop() if stack else 0
        stack.append(a)
        stack.append(a)
    elif cmd == '\\':
        a = stack.pop() if stack else 0
        b = stack.pop() if stack else 0
        stack.append(a)
        stack.append(b)
    elif cmd == '$':
        if stack:
            stack.pop()
    elif cmd == '.':
        a = stack.pop() if stack else 0
        out.write(str(a) + ' ')
    elif cmd == ',':
        a = stack.pop() if stack else 0
        out.write(chr(a % 256))
    elif cmd == '#':
        x = (x + dx) % GRID_W
        y = (y + dy) % GRID_H
    elif cmd == 'g':
        a, b = stack.pop(), stack.pop()
        ch_val = ord(matrix[b][a]) if (0 <= b < GRID_H and 0 <= a < GRID_W) else 0
        stack.append(ch_val)
    elif cmd == 'p':
        a, b, v = stack.pop(), stack.pop(), stack.pop()
        if 0 <= b < GRID_H and 0 <= a < GRID_W:
            matrix[b][a] = chr(v % 256)
    elif cmd == '&':
        num = inp.next_number()
        if num is None:
            return 'stop'
        else:
            stack.append(num)
    elif cmd == '~':
        ch = inp.next_byte()
        if ch is None:
            return 'stop'
        stack.append(ord(ch[0]))
    elif cmd == '@':
        return 'stop'
    elif cmd == 'F' and val['fung98']:
        nx = (x + dx) % GRID_W
        ny = (y + dy) % GRID_H
        nxt_cmd = matrix[ny][nx]
        if nxt_cmd.isdigit():
            key = f'EX{int(nxt_cmd)}'
            fn = fps.get(key)
            if fn:
                fn_ctx = {
                    'add': lambda v: stack.append(v),
                    'take': lambda: stack.pop() if stack else 0,
                    'stack_view': lambda: list(stack),
                    'get_matrix': lambda: matrix,
                    'loc': lambda: (x, y, dx, dy),
                    'out': out,
                    'inp': inp
                }
                try:
                    fn(fn_ctx, [])
                except Exception:
                    print(f"Extension {key} failed", file=sys.stderr)
            x = nx
            y = ny
        else:
            stack.append(ord('F'))

    return (x, y, dx, dy, stack, matrix, txt_mode, inp, out, fps)


def run_program(matrix, inp_src, out_dest, max_ops=10_000_000, fung98=False, extensions=None):
    if extensions is None:
        extensions = create_extensions() if fung98 else {}

    px, py = 0, 0
    mx, my = 1, 0
    data_stack = []
    in_text = False

    ext_ctx = {'fung98': fung98}

    fn_ctx = (px, py, mx, my, data_stack, matrix, in_text, inp_src, out_dest, extensions)

    ops = 0
    while ops < max_ops:
        ops += 1

        result = process_cmd(ext_ctx, fn_ctx)

        if result == 'stop':
            break
        elif result is not None:
            px, py, mx, my, data_stack, matrix, in_text, inp_src, out_dest, extensions = result

        px = (px + mx) % GRID_W
        py = (py + my) % GRID_H

        fn_ctx = (px, py, mx, my, data_stack, matrix, in_text, inp_src, out_dest, extensions)

    return ops


def main():
    parser = argparse.ArgumentParser(
        description="Befunge executor — runs 2D flow programs."
    )
    parser.add_argument("source", help="Program file path or direct code.")
    parser.add_argument("-i", "--input", help="Input data file.", default=None)
    parser.add_argument("-f", "--fung98", action="store_true", help="Enable Funge-98 extensions.")
    args = parser.parse_args()

    if any(c in args.source for c in ['>', '<', 'v', '^', '@', '+', '-']):
        code_lines = [args.source]
    else:
        import os
        if os.path.exists(args.source):
            with open(args.source, "r", encoding="utf-8") as f:
                code_text = f.read()
            code_lines = code_text.splitlines(True)
        else:
            code_lines = args.source.splitlines(True)

    input_data = b""
    if args.input:
        try:
            with open(args.input, "rb") as f:
                input_data = f.read()
        except FileNotFoundError:
            print(f"Input file {args.input} not found.", file=sys.stderr)
            sys.exit(1)

    field = init_field(code_lines)
    data_src = DataFeeder(input_data)
    ops_executed = run_program(field, data_src, sys.stdout, fung98=args.fung98)

    # Опционально: вывод статистики
    sys.stderr.write(f"\nExecuted {ops_executed} operations\n")


if __name__ == "__main__":
    main()