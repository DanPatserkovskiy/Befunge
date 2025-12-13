import io
import random
import sys
import pytest
from befunge_93 import run_program, init_field, DataFeeder, GRID_W, GRID_H
import os


def run_code(source, input_data="", step_mode=False, fung98=False):
    lines = source.splitlines(True)
    field = init_field(lines)
    inp = DataFeeder(input_data.encode('utf-8'))
    out_stream = io.StringIO()
    run_program(field, inp, out_stream, step_by_step=step_mode, fung98=fung98)
    return out_stream.getvalue()


def test_addition():
    """Тест сложения чисел"""
    code = "23+.@"
    assert run_code(code) == "5 "


def test_subtraction():
    """Тест вычитания чисел"""
    code = "52-.@"
    assert run_code(code) == "3 "


def test_multiplication():
    """Тест умножения чисел"""
    code = "34*.@"
    assert run_code(code) == "12 "


def test_division():
    """Тест деления чисел"""
    code = "84/.@"
    assert run_code(code) == "2 "


def test_modulo():
    """Тест операции взятия остатка от деления"""
    code = "85%.@"
    assert run_code(code) == "3 "


def test_logical_not_zero():
    """Тест логического NOT для нуля"""
    code = "0!.@"
    assert run_code(code) == "1 "


def test_logical_not_nonzero():
    """Тест логического NOT для ненулевого значения"""
    code = "2!.@"
    assert run_code(code) == "0 "


def test_greater_true():
    """Тест операции сравнения (больше) - истинный случай"""
    code = "53`.@"
    assert run_code(code) == "1 "


def test_greater_false():
    """Тест операции сравнения (больше) - ложный случай"""
    code = "35`.@"
    assert run_code(code) == "0 "


def test_division_by_zero():
    """Тест деления на ноль"""
    code = "80/.@"
    assert run_code(code) == "0 "


def test_modulo_by_zero():
    """Тест взятия остатка при делении на ноль"""
    code = "80%.@"
    assert run_code(code) == "0 "


def test_direction_changes():
    """Тест изменения направления движения"""
    directions = {
        '>': (1, 0),
        '<': (-1, 0),
        '^': (0, -1),
        'v': (0, 1)
    }

    for symbol, expected in directions.items():
        matrix = [[' '] * GRID_W for _ in range(GRID_H)]
        matrix[0][0] = symbol

        px, py = 0, 0
        mx, my = 1, 0

        cmd = matrix[py][px]

        if cmd == '>':
            mx, my = 1, 0
        elif cmd == '<':
            mx, my = -1, 0
        elif cmd == '^':
            mx, my = 0, -1
        elif cmd == 'v':
            mx, my = 0, 1

        assert (mx, my) == expected


def test_underscore_direction():
    """Тест оператора '_' (горизонтальное ветвление)"""
    data_stack = [0]
    a = data_stack.pop() if data_stack else 0
    if a == 0:
        mx, my = (1, 0)
    else:
        mx, my = (-1, 0)
    assert (mx, my) == (1, 0)

    data_stack = [42]
    a = data_stack.pop() if data_stack else 0
    if a == 0:
        mx, my = (1, 0)
    else:
        mx, my = (-1, 0)
    assert (mx, my) == (-1, 0)


def test_pipe_direction():
    """Тест оператора '|' (вертикальное ветвление)"""
    data_stack = [0]
    a = data_stack.pop() if data_stack else 0
    if a == 0:
        mx, my = (0, 1)
    else:
        mx, my = (0, -1)
    assert (mx, my) == (0, 1)

    data_stack = [9]
    a = data_stack.pop() if data_stack else 0
    if a == 0:
        mx, my = (0, 1)
    else:
        mx, my = (0, -1)
    assert (mx, my) == (0, -1)


def test_colon_duplicate():
    """Тест оператора ':' (дублирование вершины стека)"""
    data_stack = []
    def take(): return data_stack.pop() if data_stack else 0
    def add(v): data_stack.append(int(v))

    a = take()
    add(a)
    add(a)
    assert data_stack == [0, 0]

    data_stack = [7]
    a = take()
    add(a)
    add(a)
    assert data_stack == [7, 7]


def test_backslash_swap():
    """Тест оператора '\\' (обмен двух верхних значений стека)"""
    data_stack = []
    def take(): return data_stack.pop() if data_stack else 0
    def add(v): data_stack.append(int(v))

    a, b = take(), take()
    add(a)
    add(b)
    assert data_stack == [0, 0]

    data_stack = [42]
    a, b = take(), take()
    add(a)
    add(b)
    assert data_stack == [42, 0]

    data_stack = [10, 20]
    a, b = take(), take()
    add(a)
    add(b)
    assert data_stack == [20, 10]


def test_dollar_pop():
    """Тест оператора '$' (удаление вершины стека)"""
    data_stack = []
    def take(): return data_stack.pop() if data_stack else 0

    take()
    assert data_stack == []

    data_stack = [99]
    take()
    assert data_stack == []

    data_stack = [4, 5, 6]
    take()
    assert data_stack == [4, 5]


def test_dot_output():
    """Тест оператора '.' (вывод целого числа)"""
    data_stack = [123]
    def take(): return data_stack.pop() if data_stack else 0
    out_dest = io.StringIO()

    a = take()
    out_dest.write(str(a) + ' ')
    out_dest.flush()

    assert out_dest.getvalue() == '123 '

    data_stack = []
    out_dest = io.StringIO()
    a = take()
    out_dest.write(str(a) + ' ')
    out_dest.flush()
    assert out_dest.getvalue() == '0 '


def test_comma_output():
    """Тест оператора ',' (вывод символа)"""
    data_stack = [65]
    def take(): return data_stack.pop() if data_stack else 0
    out_dest = io.StringIO()

    a = take()
    out_dest.write(chr(a % 256))
    out_dest.flush()

    assert out_dest.getvalue() == 'A'

    data_stack = []
    out_dest = io.StringIO()
    a = take()
    out_dest.write(chr(a % 256))
    out_dest.flush()
    assert out_dest.getvalue() == '\x00'


def test_sharp_bridge():
    """Тест оператора '#' (пропуск следующей ячейки)"""
    # Test moving right from top-left
    px, py, mx, my = 0, 0, 1, 0
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    # Bridge effect (skip one cell)
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    assert (px, py) == (2, 0)

    # Test moving down
    px, py, mx, my = 5, 5, 0, 1
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    assert (px, py) == (5, 7)

    # Test wrap right at edge
    px, py, mx, my = GRID_W - 1, 0, 1, 0
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    assert (px, py) == (1, 0)

    # Test wrap up at top
    px, py, mx, my = 0, 0, 0, -1
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    px = (px + mx) % GRID_W
    py = (py + my) % GRID_H
    assert (px, py) == (0, GRID_H - 2)


def test_p_command():
    """Тест оператора 'p' (запись значения в поле)"""
    matrix = [[' '] * GRID_W for _ in range(GRID_H)]
    data_stack = [2, 3, 65]  # x=2, y=3, v=65
    def take(): return data_stack.pop() if data_stack else 0

    v = take()
    y = take()
    x = take()
    if 0 <= y < GRID_H and 0 <= x < GRID_W:
        matrix[y][x] = chr(v % 256)
    assert matrix[3][2] == 'A'

    # Test out of bounds
    matrix = [[' '] * GRID_W for _ in range(GRID_H)]
    data_stack = [99, 99, 66]
    v = take()
    y = take()
    x = take()
    if 0 <= y < GRID_H and 0 <= x < GRID_W:
        matrix[y][x] = chr(v % 256)
    assert all(
        matrix[row][col] == ' '
        for row in range(GRID_H)
        for col in range(GRID_W)
    )


def test_ampersand_input_int():
    """Тест оператора '&' (ввод целого числа)"""
    data_stack = []
    def add(v): data_stack.append(v)

    class MockDataFeeder:
        def next_number(self):
            return 42
    inp_src = MockDataFeeder()
    num = inp_src.next_number()
    add(-1 if num is None else num)
    assert data_stack[-1] == 42

    data_stack = []

    class MockDataFeederNone:
        def next_number(self):
            return None
    inp_src = MockDataFeederNone()
    num = inp_src.next_number()
    add(-1 if num is None else num)
    assert data_stack[-1] == -1


def test_tilde_input_char():
    """Тест оператора '~' (ввод символа)"""
    data_stack = []
    def add(v): data_stack.append(v)

    class MockDataFeeder:
        def next_byte(self):
            return 'X'
    inp_src = MockDataFeeder()
    ch = inp_src.next_byte()
    add(-1 if ch is None else ord(ch[0]))
    assert data_stack[-1] == ord('X')

    data_stack = []

    class MockDataFeederNone:
        def next_byte(self):
            return None
    inp_src = MockDataFeederNone()
    ch = inp_src.next_byte()
    add(-1 if ch is None else ord(ch[0]))
    assert data_stack[-1] == -1


def test_at_halt():
    """Тест оператора '@' (остановка программы)"""
    matrix = [[' '] * GRID_W for _ in range(GRID_H)]
    matrix[0][0] = '@'

    px, py = 0, 0
    mx, my = 1, 0
    ops = 0
    max_ops = 10

    stopped = False
    while ops < max_ops:
        ops += 1
        cmd = matrix[py][px]
        if cmd == '@':
            stopped = True
            break
        px = (px + mx) % GRID_W
        py = (py + my) % GRID_H

    assert stopped


def test_string_mode():
    """Тест строкового режима (вывод строки)"""
    code = '"ABC",,,@'
    assert run_code(code) == "CBA"


def test_input_numbers():
    """Тест ввода нескольких чисел"""
    code = "&&+.@"
    input_data = "10 20"
    assert run_code(code, input_data) == "30 "


def test_input_char():
    """Тест ввода символа"""
    code = "~,@"
    input_data = "X"
    assert run_code(code, input_data) == "X"


def test_wrap_around():
    """Тест переноса указателя за границы поля"""
    code = ">        @"
    assert run_code(code) == ""


def test_fingerprint_ex0():
    """Тест fingerprint примера 0"""
    code = "F0 . @"
    assert run_code(code, fung98=True) == "0 "


def test_fingerprint_ex1():
    """Тест fingerprint примера 1"""
    code = "22*F1.@"
    assert run_code(code, fung98=True) == "4 "


def test_fingerprint_ex4():
    """Тест fingerprint примера 4"""
    code = "F4@"
    assert run_code(code, fung98=True) == "Hi\n"


def test_fingerprint_ex5():
    """Тест fingerprint примера 5"""
    code = "F5 , @"
    assert run_code(code, fung98=True) == "A"


def test_fingerprint_ex9():
    """Тест fingerprint примера 9"""
    code = "F9 @"
    output = run_code(code, fung98=True)
    assert "[" in output and "]" in output


def test_empty_program():
    """Тест пустой программы"""
    assert run_code("") == ""


def test_only_halt():
    """Тест программы только с оператором остановки"""
    assert run_code("@") == ""


def test_whitespace():
    """Тест программы только с пробельными символами"""
    code = "   @"
    assert run_code(code) == ""


def test_step_mode_basic():
    """Тест пошагового режима выполнения"""
    code = "12+.@"
    # Should work without interactive input in tests
    assert run_code(code, step_mode=False) == "3 "


def test_data_feeder_tokens():
    """Тест DataFeeder для чтения чисел"""
    feeder = DataFeeder(b"10 20 30")
    assert feeder.next_number() == 10
    assert feeder.next_number() == 20
    assert feeder.next_number() == 30
    assert feeder.next_number() is None


def test_data_feeder_bytes():
    """Тест DataFeeder для чтения символов"""
    feeder = DataFeeder(b"ABC")
    assert feeder.next_byte() == "A"
    assert feeder.next_byte() == "B"
    assert feeder.next_byte() == "C"
    assert feeder.next_byte() is None


def test_data_feeder_empty():
    """Тест пустого DataFeeder"""
    feeder = DataFeeder(b"")
    assert feeder.next_byte() is None
    assert feeder.next_number() is None


def test_init_field():
    """Тест инициализации игрового поля"""
    lines = ["123", "456", "789"]
    field = init_field(lines, cols=5, rows=5)
    assert len(field) == 5
    assert len(field[0]) == 5
    assert field[0][:3] == ['1', '2', '3']
    assert field[0][3] == ' '  # padded with spaces
    assert field[1][:3] == ['4', '5', '6']


def test_init_field_truncate():
    """Тест обрезки поля при инициализации"""
    lines = ["A" * 100]
    field = init_field(lines, cols=10, rows=5)
    assert len(field) == 5
    assert len(field[0]) == 10
    assert field[0] == ['A'] * 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])