"""Пошаговые математические объяснения для всех шаблонов задач Math Quest.

Каждый шаг привязан к реально сгенерированной функции/коэффициентам,
а не к абстрактному «примените правило».
"""
from __future__ import annotations
import sympy as sp
from math_engine import X


def s(title: str, latex: str, note: str) -> dict:
    return {'title': title, 'latex': latex, 'note': note}


def build_steps(topic: str, difficulty: str, expr: sp.Expr, result: sp.Expr,
                *, a: int, b: int, c: int, n: int,
                lower: int | None = None, upper: int | None = None,
                point: sp.Expr | None = None) -> list[dict]:
    L = sp.latex
    if topic == 'derivative':
        if difficulty == 'easy':
            terms = expr.as_ordered_terms()
            line = '+'.join(r'\frac{d}{dx}\left(' + L(t) + r'\right)' for t in terms)
            return [
                s('Раздели сумму на слагаемые', r'\frac{d}{dx}\left(' + L(expr) + r'\right)=' + line,
                  'Производная суммы равна сумме производных. Постоянное слагаемое даёт ноль.'),
                s('Используй правило степени', rf'\frac{{d}}{{dx}}x^{{{n}}}={n}x^{{{n-1}}},\qquad \frac{{d}}{{dx}}x=1',
                  'Коэффициенты перед функциями сохраняются.'),
                s('Собери ответ', rf'f\prime(x)={L(result)}',
                  'Проверь степень у каждого слагаемого: она уменьшилась на единицу.'),
            ]
        if difficulty == 'medium':
            if expr.has(sp.sin) or expr.has(sp.cos) or expr.has(sp.exp):
                func = next(iter(expr.atoms(sp.sin, sp.cos, sp.exp)))
                u = func.args[0]
                return [
                    s('Найди внутреннюю функцию', rf'u={L(u)},\qquad u\prime={L(sp.diff(u, X))}',
                      'Внутри синуса, косинуса или экспоненты стоит выражение, зависящее от x.'),
                    s('Примени правило цепочки',
                      rf'\frac{{d}}{{dx}}{L(func)}={L(sp.diff(func.func(sp.Symbol('u')), sp.Symbol('u')))}\cdot {L(sp.diff(u, X))}' if u != X else rf'\frac{{d}}{{dx}}{L(func)}={L(sp.diff(func,X))}',
                      'Дифференцируй внешнюю функцию и умножай на производную внутренней.'),
                    s('Учти множитель и упрости', rf'f\prime(x)={L(result)}',
                      'Коэффициент перед функцией остаётся в производной.'),
                ]
            u = b * X + c
            return [
                s('Обозначь внутреннее выражение', rf'u={L(u)},\qquad u\prime={b}',
                  'В степени находится линейная функция.'),
                s('Примени цепочку к степени',
                  rf'\frac{{d}}{{dx}}\left(u^{{{n}}}\right)={n}u^{{{n-1}}}\cdot u\prime',
                  'Нельзя забывать множитель — производную того, что внутри скобок.'),
                s('Подставь выражение обратно', rf'f\prime(x)={L(result)}',
                  'Выражение можно оставить в скобках или раскрыть.'),
            ]
        if expr.has(sp.sin):
            u = a * X**2 + b
            v = sp.sin(c * X)
            up, vp = sp.diff(u,X), sp.diff(v,X)
            return [
                s('Раздели произведение', rf'u={L(u)},\quad v={L(v)}',
                  'У функции два множителя. Для каждого найдём производную.'),
                s('Вычисли производные множителей', rf'u\prime={L(up)},\quad v\prime={L(vp)}',
                  'В производной sin(cx) появляется дополнительный множитель c.'),
                s('Примени правило произведения', rf'(uv)\prime=u\prime v+uv\prime',
                  'Складываем два произведения: производная первого × второй и наоборот.'),
                s('Запиши результат', rf'f\prime(x)={L(result)}',
                  'Это сумма двух слагаемых; не перемножай производные друг с другом.'),
            ]
        if expr.has(sp.exp):
            u = a*X**2+b*X
            return [
                s('Найди показатель экспоненты', rf'u={L(u)}', 'Здесь внешняя функция — e в степени u.'),
                s('Продифференцируй показатель', rf'u\prime={L(sp.diff(u,X))}',
                  'Для сложной экспоненты производная показателя обязательна.'),
                s('Примени правило цепочки', rf'\frac{{d}}{{dx}}e^u=e^u\cdot u\prime',
                  'Сама экспонента при дифференцировании не меняется.'),
                s('Итоговая производная', rf'f\prime(x)={L(result)}',
                  'Получили исходную экспоненту, умноженную на производную показателя.'),
            ]
        u, v = a*X+b, X**2+1
        return [
            s('Выдели числитель и знаменатель', rf'u={L(u)},\quad v={L(v)}',
              'Здесь работает правило производной частного.'),
            s('Вычисли их производные', rf'u\prime={L(sp.diff(u,X))},\quad v\prime={L(sp.diff(v,X))}',
              'Найди производную каждого многочлена отдельно.'),
            s('Примени правило частного', rf'\left(\frac uv\right)\prime=\frac{{u\prime v-uv\prime}}{{v^2}}',
              'Обрати внимание на минус в числителе и квадрат знаменателя.'),
            s('Упрости результат', rf'f\prime(x)={L(result)}',
              'Знаменатель не обращается в ноль для действительных x.'),
        ]

    if topic == 'integral':
        if difficulty == 'easy':
            return [
                s('Используй линейность интеграла', rf'\int\left({L(expr)}\right)dx={a}\int x^{{{n}}}dx+{b}\int 1\,dx',
                  'Постоянные множители можно вынести за знак интеграла.'),
                s('Увеличь степень на единицу', rf'\int x^{{{n}}}dx=\frac{{x^{{{n+1}}}}}{{{n+1}}},\qquad \int 1\,dx=x',
                  'Для x^n используем формулу степенной первообразной.'),
                s('Запиши семейство первообразных', rf'F(x)={L(result)}+C',
                  'Все ответы отличаются только на константу C.'),
                s('Проверь производной', rf'\frac{{d}}{{dx}}\left({L(result)}+C\right)={L(expr)}',
                  'Если получили исходную функцию, интегрирование выполнено верно.'),
            ]
        if difficulty == 'medium':
            func = next(iter(expr.atoms(sp.sin,sp.cos,sp.exp)))
            u = func.args[0]
            return [
                s('Введи замену', rf'u={L(u)},\qquad du={L(sp.diff(u,X))}\,dx',
                  'Аргумент тригонометрической или показательной функции обозначим u.'),
                s('Учти коэффициент при x',
                  rf'\int {L(expr)}\,dx=\frac{{{a}}}{{{b}}}\int {L(func.func(X).subs(X,sp.Symbol("u")))}\,du',
                  'Поскольку du = b dx, появляется деление на b.'),
                s('Используй табличный интеграл', rf'F(x)={L(result)}+C',
                  'Возвращаем исходную переменную x.'),
                s('Проверь результат', rf'F\prime(x)={L(expr)}',
                  'Производная первообразной должна совпадать с подынтегральной функцией.'),
            ]
        func = next(iter(expr.atoms(sp.sin,sp.cos,sp.exp)))
        if sp.simplify(func.args[0] - b*X) == 0:
            u = X
            dv = sp.simplify(expr / X)
            v = sp.integrate(dv, X)
            return [
                s('Выбери u и dv', rf'u={L(u)},\qquad dv={L(dv)}\,dx',
                  'При интегрировании по частям удобно взять u = x, потому что его производная равна 1.'),
                s('Найди du и v', rf'du=dx,\qquad v={L(v)}',
                  'Производную u находим дифференцированием, а v — интегрированием dv.'),
                s('Примени формулу по частям', rf'\int u\,dv=uv-\int v\,du',
                  'Исходный интеграл сводится к более простому, где нет множителя x.'),
                s('Вычисли оставшийся интеграл', rf'F(x)={L(result)}+C',
                  'Проверь: производная ответа равна исходному выражению.'),
            ]
        u = b*X**2
        uf = func.func(sp.Symbol('u'))
        return [
            s('Заметь внутреннюю функцию', rf'u={L(u)},\qquad du={2*b}x\,dx',
              'Множитель x рядом с функцией помогает сделать замену u = bx².'),
            s('Перейди к переменной u',
              rf'\int {L(expr)}\,dx=\frac{{{a}}}{{{2*b}}}\int {L(uf)}\,du',
              'Из du = 2bx dx следует x dx = du/(2b).'),
            s('Вычисли табличный интеграл', rf'F(x)={L(result)}+C',
              'Возвращаемся от u к выражению bx².'),
            s('Проверь дифференцированием', rf'F\prime(x)={L(expr)}',
              'Цепочка при обратной проверке возвращает множитель 2bx.'),
        ]

    if topic == 'definite':
        assert lower is not None and upper is not None
        primitive = sp.integrate(expr,X)
        low_value, high_value = sp.simplify(primitive.subs(X,lower)),sp.simplify(primitive.subs(X,upper))
        return [
            s('Найди первообразную', rf'F(x)={L(primitive)}',
              'Интегрируем по x; произвольная константа сократится при вычитании.'),
            s('Вспомни Ньютона — Лейбница',
              rf'\int_{{{lower}}}^{{{upper}}}f(x)\,dx=F({upper})-F({lower})',
              'Вычитаем значение первообразной на нижней границе из значения на верхней.'),
            s('Вычисли значения на границах',
              rf'F({upper})={L(high_value)},\qquad F({lower})={L(low_value)}',
              'Подставляем числа в найденную первообразную, а не в исходную функцию.'),
            s('Получи ответ', rf'{L(high_value)}-\left({L(low_value)}\right)={L(result)}',
              'Интеграл — площадь со знаком: ниже оси OX вклад отрицательный.'),
        ]

    if topic == 'limit':
        assert point is not None
        if difficulty == 'easy':
            return [
                s('Проверь непрерывность', rf'f(x)={L(expr)},\qquad x\to {L(point)}',
                  'Многочлен непрерывен при любом действительном x.'),
                s('Подставь значение x', rf'f({L(point)})={L(expr.subs(X,point))}',
                  'Здесь нет неопределённости вида 0/0.'),
                s('Запиши предел', rf'\lim_{{x\to {L(point)}}}f(x)={L(result)}',
                  'При непрерывности предел совпадает со значением функции.'),
            ]
        if expr.has(sp.sin):
            return [
                s('Подстановка приводит к 0/0', rf'\lim_{{x\to0}}\frac{{\sin({a}x)}}{{\sin({b}x)}}',
                  'В числителе и знаменателе синусы стремятся к нулю.'),
                s('Выдели замечательные пределы',
                  rf'\frac{{\sin({a}x)}}{{\sin({b}x)}}=\frac{{{a}}}{{{b}}}\cdot\frac{{\sin({a}x)}}{{{a}x}}\cdot\frac{{{b}x}}{{\sin({b}x)}}',
                  'Для sin(t)/t при t → 0 предел равен 1.'),
                s('Перемножь полученные пределы', rf'\lim_{{x\to0}}f(x)={L(result)}',
                  'Оба вспомогательных отношения стремятся к единице.'),
            ]
        if difficulty == 'medium':
            factor = rf'\frac{{(x-{a})(x+{a})}}{{x-{a}}}'
            simplified = X+a
        else:
            factor = rf'\frac{{(x-{a})(x^2+{a}x+{a*a})}}{{x-{a}}}'
            simplified = X**2 + a*X + a*a
        return [
            s('Подстановка даёт неопределённость', rf'\frac{{0}}{{0}}',
              'Здесь нельзя просто делить на ноль: сначала преобразуем дробь.'),
            s('Разложи числитель на множители', rf'{L(expr)}={factor}',
              'В числителе используется разность квадратов или кубов.'),
            s('Сократи общий множитель', rf'f(x)={L(simplified)},\qquad x\ne {a}',
              'Сокращать можно только при x ≠ a, но для предела это допустимо.'),
            s('Подставь x в упрощённое выражение',
              rf'\lim_{{x\to {a}}}f(x)={L(simplified.subs(X,a))}={L(result)}',
              'На графике в самой точке может остаться «дырка», но предел существует.'),
        ]
    raise ValueError('Неизвестная тема')
