"""Содержимое математических задач и безопасная проверка ответов.

Пользовательские математические выражения никогда не передаются в eval/sympify.
"""
from __future__ import annotations

import ast
import math
import random
import re
from dataclasses import dataclass

import sympy as sp

X = sp.Symbol('x', real=True)
TOPICS = {
    'derivative': 'Производные',
    'integral': 'Неопределённые интегралы',
    'definite': 'Определённые интегралы',
    'limit': 'Пределы',
}
DIFFICULTIES = {'easy': 10, 'medium': 20, 'hard': 30}


@dataclass
class GeneratedTask:
    topic: str
    difficulty: str
    question_latex: str
    answer: sp.Expr
    hint: str
    explanation: str
    graph: dict
    answer_latex: str
    steps: list[dict]


SAFE_FUNCS = {'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
              'exp': sp.exp, 'log': sp.log, 'ln': sp.log,
              'sqrt': sp.sqrt, 'Abs': sp.Abs, 'abs': sp.Abs}
SAFE_NAMES = {'x': X, 'C': sp.Symbol('C', real=True), 'pi': sp.pi, 'E': sp.E}


def parse_answer(raw: str) -> sp.Expr:
    """Ограниченный парсер без исполнения произвольного Python-кода."""
    if not isinstance(raw, str):
        raise ValueError('Ответ должен быть строкой.')
    raw = raw.strip().replace('^', '**').replace('π', 'pi').replace('−', '-')
    raw = re.sub(r'(?<=\d)(?=[A-Za-z(])', '*', raw)
    raw = re.sub(r'(?<=\))(?=[\dx(])', '*', raw)
    raw = re.sub(r'(?<=x)(?=\()', '*', raw)
    if not raw or len(raw) > 120:
        raise ValueError('Напиши выражение длиной от 1 до 120 символов.')
    try:
        tree = ast.parse(raw, mode='eval')
    except SyntaxError as exc:
        raise ValueError('Не удалось прочитать формулу. Например, пиши 3*x^2.') from exc
    if sum(1 for _ in ast.walk(tree)) > 65:
        raise ValueError('Слишком сложное выражение.')

    def convert(node, depth=0):
        if depth > 15:
            raise ValueError('Слишком много вложенных скобок.')
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if len(str(node.value)) > 10 or abs(node.value) > 100000:
                raise ValueError('Слишком большое число.')
            return sp.Rational(str(node.value))
        if isinstance(node, ast.Name) and node.id in SAFE_NAMES:
            return SAFE_NAMES[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = convert(node.operand, depth + 1)
            return val if isinstance(node.op, ast.UAdd) else -val
        if isinstance(node, ast.BinOp):
            left = convert(node.left, depth + 1)
            if isinstance(node.op, ast.Pow):
                exponent_node = node.right
                if isinstance(exponent_node, ast.Constant) and type(exponent_node.value) is int:
                    exponent = exponent_node.value
                elif (isinstance(exponent_node, ast.UnaryOp) and
                      isinstance(exponent_node.op, ast.USub) and
                      isinstance(exponent_node.operand, ast.Constant) and
                      type(exponent_node.operand.value) is int):
                    exponent = -exponent_node.operand.value
                else:
                    raise ValueError('Степень должна быть целым числом от −12 до 12.')
                if not -12 <= exponent <= 12:
                    raise ValueError('Степень должна быть от −12 до 12.')
                return left ** exponent
            right = convert(node.right, depth + 1)
            if isinstance(node.op, ast.Add): return left + right
            if isinstance(node.op, ast.Sub): return left - right
            if isinstance(node.op, ast.Mult): return left * right
            if isinstance(node.op, ast.Div): return left / right
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in SAFE_FUNCS and len(node.args) == 1 and not node.keywords):
            return SAFE_FUNCS[node.func.id](convert(node.args[0], depth + 1))
        raise ValueError('Разрешены числа, x, + − * / ^, скобки, sin, cos, exp, log, sqrt.')
    result = convert(tree.body)
    if result.has(sp.nan, sp.zoo) or result in (sp.oo, -sp.oo):
        raise ValueError('В ответе не должно быть деления на ноль.')
    return result


def _values(expr: sp.Expr, xs: list[float]) -> list[float | None]:
    """Возвращает только безопасные конечные числа для графика."""
    f = sp.lambdify(X, expr, modules='math')
    result = []
    for x in xs:
        try:
            y = float(f(x))
            result.append(round(y, 6) if math.isfinite(y) and abs(y) <= 500 else None)
        except (ValueError, ZeroDivisionError, OverflowError, TypeError):
            result.append(None)
    return result


def _grid(a: float, b: float, count=241) -> list[float]:
    return [round(a + (b - a) * i / (count - 1), 7) for i in range(count)]


def _graph(topic: str, expr: sp.Expr, primitive: sp.Expr | None = None,
           lo: float | None = None, hi: float | None = None,
           target: sp.Expr | None = None) -> dict:
    if topic == 'definite':
        left, right = float(lo), float(hi)
        xs = _grid(min(-1, left - 1), max(5, right + 1))
        area_x = _grid(left, right, 181)
        F = primitive if primitive is not None else sp.integrate(expr, X)
        delta = sp.simplify(F - F.subs(X, lo))
        return {'kind': 'area', 'x': xs, 'y': _values(expr, xs),
                'area_x': area_x, 'area_y': _values(expr, area_x),
                'accumulated': _values(delta, area_x),
                'a': left, 'b': right}
    if topic == 'integral':
        # Все сгенерированные первообразные для этой темы непрерывны на [-3, 3].
        xs = _grid(-3, 3)
        return {'kind': 'family', 'x': xs, 'y': _values(expr, xs),
                'primitive': _values(primitive, xs)}
    if topic == 'derivative':
        xs = _grid(-3, 3)
        return {'kind': 'tangent', 'x': xs, 'y': _values(expr, xs),
                'dy': _values(sp.diff(expr, X), xs)}
    if target == sp.oo:
        xs = _grid(0.4, 20, 261)
        return {'kind': 'limit', 'x': xs, 'y': _values(expr, xs), 'at': 'inf'}
    point = float(target)
    xs = _grid(point - 3, point + 3, 281)
    lim = sp.limit(expr, X, target)
    y_lim = float(lim) if lim.is_finite and abs(float(lim)) < 500 else None
    defined_at = expr.subs(X, target).is_finite is True
    return {'kind': 'limit', 'x': xs, 'y': _values(expr, xs),
            'at': point, 'limit': y_lim, 'defined_at': defined_at}


def make_task(topic: str, difficulty: str) -> GeneratedTask:
    from solution_steps import build_steps
    if topic not in TOPICS or difficulty not in DIFFICULTIES:
        raise ValueError('Выбери тему и сложность.')
    a, b, c = (random.randint(1, 4) for _ in range(3))
    n = random.randint(2, 4)

    if topic == 'derivative':
        if difficulty == 'easy':
            expr = a * X**n + b * X + c
            hint = 'Для x^n производная равна n·x^(n−1). Константа превращается в ноль.'
            method = 'Применяем правило степени к каждому слагаемому.'
        elif difficulty == 'medium':
            expr = random.choice([a * sp.sin(b * X), a * sp.cos(b * X),
                                  a * sp.exp(b * X), a * (b * X + c)**n])
            hint = 'Используй правило цепочки: производная внешней функции умножается на производную внутренней.'
            method = 'Применяем правило цепочки для сложной функции.'
        else:
            expr = random.choice([(a * X**2 + b) * sp.sin(c * X),
                                  sp.exp(a * X**2 + b * X), (a * X + b) / (X**2 + 1)])
            hint = 'Проверь правило произведения, частного или сложной функции.'
            method = 'Используем правило произведения, частного либо цепочки.'
        result = sp.diff(expr, X)
        explanation = method + ' Получаем производную исходной функции.'
        return GeneratedTask(topic, difficulty, rf'f(x)={sp.latex(expr)},\quad f\,\!\prime(x)=\;?',
                             result, hint, explanation, _graph(topic, expr), sp.latex(result),
                             build_steps(topic, difficulty, expr, result, a=a, b=b, c=c, n=n))

    if topic == 'integral':
        if difficulty == 'easy':
            expr = a * X**n + b
            hint = 'Для x^n первообразная равна x^(n+1)/(n+1).'
            method = 'Интегрируем каждый член отдельно, увеличивая степень на единицу.'
        elif difficulty == 'medium':
            expr = random.choice([a * sp.sin(b * X), a * sp.cos(b * X), a * sp.exp(b * X)])
            hint = 'Вспомни табличные интегралы и раздели на коэффициент при x.'
            method = 'Используем табличный интеграл и учитываем коэффициент при x.'
        else:
            expr = random.choice([a * X * sp.exp(b * X**2),
                                  a * X * sp.cos(b * X**2),
                                  a * X * sp.sin(b * X**2),
                                  a * X * sp.exp(b * X),
                                  a * X * sp.sin(b * X)])
            hint = ('Если внутри функции bx², попробуй замену u=bx². '
                    'Если внутри bx, используй интегрирование по частям: ∫u dv = uv − ∫v du.')
            method = 'Используем замену переменной или интегрирование по частям.'
        primitive = sp.integrate(expr, X)
        explanation = method + ' Все первообразные отличаются на произвольную константу C.'
        return GeneratedTask(topic, difficulty, rf'\int\!\left({sp.latex(expr)}\right)\,dx',
                             primitive, hint, explanation, _graph(topic, expr, primitive),
                             sp.latex(primitive) + '+C',
                             build_steps(topic, difficulty, expr, primitive, a=a, b=b, c=c, n=n))

    if topic == 'definite':
        left = random.randint(-2, 0)
        right = random.randint(1, 3)
        if difficulty == 'easy':
            expr = a * X + b
            hint = 'Сначала найди первообразную F(x), затем вычисли F(b)−F(a).'
        elif difficulty == 'medium':
            expr = random.choice([a * X**2 - b, a * X**2 + b * X, a * X**3])
            hint = 'По формуле Ньютона—Лейбница интеграл равен F(верхний предел)−F(нижний предел).'
        else:
            expr = random.choice([a * X**3 - b * X, a * (X**2 - b), a * sp.sin(X)])
            hint = 'Положительные участки дают положительный вклад, отрицательные — отрицательный.'
        primitive = sp.integrate(expr, X)
        value = sp.simplify(primitive.subs(X, right) - primitive.subs(X, left))
        explanation = (f'Формула Ньютона—Лейбница: F({right}) − F({left}). '
                       'Закрашенная область показывает алгебраическую площадь: ниже оси OX вклад отрицательный.')
        return GeneratedTask(topic, difficulty,
                             rf'\int_{{{left}}}^{{{right}}}\left({sp.latex(expr)}\right)\,dx',
                             value, hint, explanation,
                             _graph(topic, expr, primitive=primitive, lo=left, hi=right), sp.latex(value),
                             build_steps(topic, difficulty, expr, value, a=a, b=b, c=c, n=n,
                                         lower=left, upper=right))

    if topic == 'limit':
        if difficulty == 'easy':
            point = random.randint(1, 3)
            expr = a * X**2 + b * X + c
            hint = 'Функция непрерывна в этой точке: можно подставить x напрямую.'
            explanation = 'Поскольку функция непрерывна, предел равен значению функции в точке.'
        elif difficulty == 'medium':
            point = a
            expr = (X**2 - a**2) / (X - a)
            hint = 'Разложи разность квадратов и сократи общий множитель.'
            explanation = 'Убираем неопределённость 0/0 разложением на множители.'
        else:
            if random.choice([True, False]):
                point = a
                expr = (X**3 - a**3) / (X - a)
                hint = 'Примени формулу разности кубов.'
                explanation = 'Разлагаем разность кубов и сокращаем множитель x−a.'
            else:
                point = sp.Integer(0)
                expr = sp.sin(a * X) / sp.sin(b * X)
                hint = 'Используй замечательный предел sin(t)/t → 1.'
                explanation = 'Используем первый замечательный предел слева и справа от точки.'
        value = sp.limit(expr, X, point)
        return GeneratedTask(topic, difficulty,
                             rf'\lim_{{x\to {sp.latex(point)}}}\left({sp.latex(expr)}\right)',
                             value, hint, explanation,
                             _graph(topic, expr, target=point), sp.latex(value),
                             build_steps(topic, difficulty, expr, value, a=a, b=b, c=c, n=n, point=point))
    raise ValueError('Неизвестная тема')


def is_correct(topic: str, expected: sp.Expr, submitted: sp.Expr) -> bool:
    try:
        if topic == 'integral':
            # Проверяем производную, поэтому любая постоянная допустима.
            return sp.simplify(sp.diff(submitted - expected, X)) == 0
        return sp.simplify(submitted - expected) == 0
    except (TypeError, ValueError, RecursionError, ZeroDivisionError):
        return False
