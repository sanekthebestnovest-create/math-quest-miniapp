"""Оригинальные варианты по пособию РХТУ 2012, глава 2 §§1–4.
Условия и разборы составлены для Math Quest, не являются перепечаткой пособия.
"""
from __future__ import annotations
import sympy as s
import math
from math_engine import X, GeneratedTask, _grid, _values, _graph

SRC='2012 · гл. 2, '
EXTRA_SECTIONS={
'int_division':('integral','Неправильные рациональные дроби',SRC+'§2, п. 4','hard','Выдели целую часть делением многочленов.'),
'int_simple_fractions':('integral','Разложение на простые дроби',SRC+'§2, п. 4','hard','Разложи знаменатель и найди неопределённые коэффициенты.'),
'int_repeated_factor':('integral','Дроби с кратным корнем',SRC+'§2, п. 4','hard','Для кратного множителя нужны дроби с разными степенями знаменателя.'),
'int_complete_square':('integral','Квадратный трёхчлен: выделение квадрата',SRC+'§2, п. 4','medium','Выдели полный квадрат и примени формулу арктангенса.'),
'int_trig_odd':('integral','Нечётные степени синуса и косинуса',SRC+'§2, п. 5','hard','Отдели один множитель sin x или cos x для замены переменной.'),
'int_trig_product':('integral','Произведение тригонометрических функций',SRC+'§2, п. 5','medium','Преобразуй произведение синуса и косинуса в сумму.'),
'int_root_trig':('integral','Иррациональности: тригонометрическая замена',SRC+'§2, п. 6','hard','Используй замену x=R sin t.'),
'def_substitution':('definite','Определённый интеграл: замена переменной',SRC+'§3, п. 4','medium','При замене переменной пересчитай обе границы.'),
'def_parts':('definite','Определённый интеграл: по частям',SRC+'§3, п. 4','hard','Примени формулу интегрирования по частям с границами.'),
'def_between':('definite','Площадь между двумя кривыми',SRC+'§3, п. 5','medium','Интегрируй разность верхней и нижней функций.'),
'def_volume':('definite','Объём тела вращения вокруг Ox',SRC+'§3, п. 5','hard','Площадь поперечного сечения равна π умножить на квадрат радиуса.'),
'def_improper_inf':('definite','Несобственный интеграл I рода',SRC+'§4, п. 1','hard','Замени бесконечную границу на T и затем найди предел.'),
'def_improper_break':('definite','Несобственный интеграл II рода',SRC+'§4, п. 2','hard','Заменяй особую нижнюю границу на ε>0 и устремляй ε к нулю.'),
'def_improper_inner':('definite','Несобственный интеграл: разрыв внутри',SRC+'§4, п. 2','hard','Разбей интеграл в особой точке; каждый предел вычисляй отдельно.'),
}

def full_values(expr,xs):
    fn=s.lambdify(X,expr,modules='math')
    out=[]
    for v in xs:
        try:
            y=float(fn(v)); out.append(round(y,6) if math.isfinite(y) else None)
        except (ValueError,ZeroDivisionError,OverflowError,TypeError): out.append(None)
    return out

def L(z): return s.latex(z)
def S(title,latex,note): return dict(title=title,latex=latex,note=note)
def J(f,a=None,b=None):
    bounds='' if a is None else rf'_{{{L(a)}}}^{{{L(b)}}}'
    return rf'\int{bounds}\left({L(f)}\right)\,dx'
def make_extra(key,idx,verify=False):
    x=X; a=s.Integer(idx+2); b=s.Integer(idx%3+2); z=s.Integer(0); one=s.Integer(1)
    topic,title,source,diff,hint=EXTRA_SECTIONS[key]
    desc='Решение: '+title+'. '+source+'. Авторский вариант.'
    def indef(f,F,steps,positive=False,q=None):
        if verify: assert (s.simplify(s.diff(F,x)-f)==0 or s.simplify(s.expand_trig(s.diff(F,x)-f))==0),(key,idx,f,F)
        if positive:
            xs=_grid(.05,4); graph={'kind':'family','x':xs,'y':_values(f,xs),'primitive':_values(F,xs),'domain_positive':True}
        else: graph=_graph('integral',f,F)
        q=q or J(f)
        if positive: q+=r',\quad x>0'
        answer=L(F)+'+C'
        return GeneratedTask(topic,diff,q,F,hint,desc,graph,answer,steps+[S('Ответ',answer,'Добавляем произвольную постоянную C.')])
    def definite(f,F,lo,hi,steps,q=None,graph=None):
        ans=s.simplify(F.subs(x,hi)-F.subs(x,lo))
        if verify:
            assert s.simplify(s.diff(F,x)-f)==0,(key,idx)
            assert s.simplify(s.integrate(f,(x,lo,hi))-ans)==0,(key,idx)
        graph=graph or _graph('definite',f,F,lo,hi)
        return GeneratedTask(topic,diff,q or J(f,lo,hi),ans,hint,desc,graph,L(ans),steps+[S('Ответ',L(ans),'Итоговое точное значение.')])
    if key=='int_division':
        den=x*x+1; num=s.expand((a*x+b)*den+2*x); f=num/den; F=a*x*x/2+b*x+s.log(den)
        return indef(f,F,[S('Выделяем целую часть',rf'{L(num)}=({L(a*x+b)})({L(den)})+2x','Степень числителя выше степени знаменателя.'),S('Разделяем интеграл',rf'{J(f)}={J(a*x+b)}+{J(2*x/den)}','Деление даёт многочлен и правильную дробь.'),S('Интегрируем остаток',rf't=1+x^2,\quad dt=2x\,dx,\quad \int\frac{{dt}}t=\ln t+C','Подстановка приводит к логарифму; t>0.'),S('Собираем результат',L(F)+'+C','Интегрируем многочлен по степенному правилу.')])
    if key in ('int_simple_fractions','int_repeated_factor'):
        d=x+1; e=x+2
        if key=='int_simple_fractions':
            den=d*e; num=s.expand(a*e+b*d); f=num/den; F=a*s.log(d)+b*s.log(e); split=rf'\frac A{{x+1}}+\frac B{{x+2}}'; ident=rf'{L(num)}=A(x+2)+B(x+1)'; coeff=rf'\begin{{cases}}A+B={a+b}\\2A+B={2*a+b}\end{{cases}}\Rightarrow A={a},\ B={b}'; parts=a/d+b/e
        else:
            den=d*d; num=s.expand(a*d+b); f=num/den; F=a*s.log(d)-b/d; split=r'\frac A{x+1}+\frac B{(x+1)^2}'; ident=rf'{L(num)}=A(x+1)+B'; coeff=rf'A={a},\quad A+B={a+b}\Rightarrow B={b}'; parts=a/d+b/d**2
        return indef(f,F,[S('Разложение на простые дроби',rf'\frac{{{L(num)}}}{{{L(den)}}}={split}','Записываем разложение с неопределёнными коэффициентами.'),S('Приравниваем числители',ident,'Приводим дроби к общему знаменателю.'),S('Определяем коэффициенты',coeff,'Сравниваем коэффициенты при одинаковых степенях x.'),S('Интегрируем простые дроби',J(parts)+'='+L(F)+'+C','На указанном промежутке x>0 выражения под логарифмами положительны.')],True)
    if key=='int_complete_square':
        den=s.expand((x+b)**2+a*a); f=1/den; F=s.atan((x+b)/a)/a
        return indef(f,F,[S('Выделяем полный квадрат',rf'{L(den)}=({L(x+b)})^2+{a*a}','Квадратный трёхчлен не обращается в ноль.'),S('Замена',rf't=\frac{{{L(x+b)}}}{{{a}}},\quad dx={a}\,dt','В знаменателе выделяем множитель a².'),S('Табличный интеграл',rf'\frac1{{{a}}}\int\frac{{dt}}{{1+t^2}}=\frac1{{{a}}}\arctan t+C','Используем табличную первообразную и возвращаемся к x.')])
    if key=='int_trig_odd':
        f=a*s.sin(x)**3*s.cos(x)**2; F=a*(s.cos(x)**5/5-s.cos(x)**3/3)
        return indef(f,F,[S('Преобразуем нечётную степень',rf'{L(f)}={a}(1-\cos^2x)\cos^2x\sin x','Оставляем один множитель sin x для дифференциала.'),S('Замена',r't=\cos x,\quad dt=-\sin x\,dx','Остальная часть выражается через t.'),S('Степенной интеграл',rf'-{a}\int(t^2-t^4)\,dt={a}\left(\frac{{t^5}}5-\frac{{t^3}}3\right)+C','Интегрируем многочлен и подставляем t=cos x.')])
    if key=='int_trig_product':
        k=a+1; f=s.sin(k*x)*s.cos(x); F=-s.cos((k+1)*x)/(2*(k+1))-s.cos((k-1)*x)/(2*(k-1))
        return indef(f,F,[S('Формула произведения в сумму',r'\sin A\cos B=\frac{\sin(A+B)+\sin(A-B)}2','Применяем формулу для двух различных аргументов.'),S('Преобразуем выражение',rf'\sin({k}x)\cos x=\frac{{\sin({k+1}x)+\sin({k-1}x)}}2','Получаем два табличных интеграла.'),S('Интегрируем',L(F)+'+C','При интегрировании каждого синуса учитываем его коэффициент при x.')])
    if key=='int_root_trig':
        R=a+3; f=1/s.sqrt(R*R-x*x); F=s.asin(x/R)
        return indef(f,F,[S('Тригонометрическая замена',rf'x={R}\sin t,\quad dx={R}\cos t\,dt','Берём t от −π/2 до π/2, поэтому cos t>0.'),S('Упрощаем радикал',rf'\sqrt{{{R*R}-x^2}}={R}\cos t','Используем 1−sin²t=cos²t.'),S('Интегрируем',r'\int dt=t+C','Возвращаемся к x с помощью обратного синуса.')],q=J(f)+rf',\quad |x|<{R}')
    if key=='def_substitution':
        f=2*x/(x*x+a); F=s.log(x*x+a); lo=z; hi=one; ans=s.log(a+1)-s.log(a)
        return definite(f,F,lo,hi,[S('Вводим новую переменную',rf't=x^2+{a},\quad dt=2x\,dx','Выполняем замену переменной.'),S('Меняем пределы',rf'x=0\Rightarrow t={a},\quad x=1\Rightarrow t={a+1}','Не оставляем прежние границы при интегрировании по t.'),S('Вычисляем',rf'\int_{{{a}}}^{{{a+1}}}\frac{{dt}}t=\left[\ln t\right]_{{{a}}}^{{{a+1}}}={L(ans)}','Используем формулу Ньютона — Лейбница.')])
    if key=='def_parts':
        f=a*x*s.exp(x); F=a*(x-1)*s.exp(x); lo=z; hi=one
        return definite(f,F,lo,hi,[S('Выбираем u и dv',rf'u=x,\quad dv={a}e^x\,dx','При дифференцировании x упрощается.'),S('Находим du и v',rf'du=dx,\quad v={a}e^x','Интегрируем экспоненту.'),S('Формула по частям',rf'\int_0^1{a}xe^x\,dx=\left[{a}xe^x\right]_0^1-{a}\int_0^1e^x\,dx','Учитываем границы для произведения.'),S('Вычисляем',rf'{a}e-{a}(e-1)={a}','Вычитаем оставшийся табличный интеграл.')])
    if key=='def_between':
        # upper/lower meet at both boundaries; region genuinely nonnegative.
        top=x+b+a*x*(1-x); bottom=x+b; f=s.expand(top-bottom); F=a*(x*x/2-x**3/3); lo=z; hi=one
        g=_graph('definite',f,F,lo,hi); g.update(kind='between',upper=_values(top,g['area_x']),lower=_values(bottom,g['area_x']))
        q=rf'\begin{{gathered}} y_1={L(top)},\quad y_2={L(bottom)}\\0\le x\le 1,\quad S=\;?\end{{gathered}}'
        return definite(f,F,lo,hi,[S('Определяем верхнюю кривую',rf'y_1-y_2={L(f)}={a}x(1-x)\ge0','На [0;1] верхний график — y₁.'),S('Записываем площадь',rf'S=\int_0^1(y_1-y_2)\,dx={J(f,lo,hi)}','Площадь между кривыми равна интегралу их разности.'),S('Вычисляем',rf'S=\left[{L(F)}\right]_0^1={L(a/6)}','Подставляем границы в первообразную.')],q,g)
    if key=='def_volume':
        # y = sqrt(a*x+b); area of each disk is π(a*x+b).
        radius=s.sqrt(a*x+b); f=s.pi*(a*x+b); F=s.pi*(a*x*x/2+b*x); lo=z; hi=one
        g=_graph('definite',f,F,lo,hi); g.update(kind='volume',radius=_values(radius,g['area_x']))
        q=rf'\begin{{gathered}}y={L(radius)},\quad 0\le x\le1\\\text{{Вращение вокруг }}Ox:\quad V=\;?\end{{gathered}}'
        return definite(f,F,lo,hi,[S('Поперечное сечение',rf'R(x)={L(radius)},\quad S(x)=\pi R^2(x)={L(f)}','Сечение перпендикулярно Ox и представляет собой круг.'),S('Формула объёма',rf'V=\int_0^1\pi R^2(x)\,dx={J(f,lo,hi)}','Интегрируем площадь сечения, а не сам радиус.'),S('Вычисляем',rf'V=\left[{L(F)}\right]_0^1={L(F.subs(x,one))}','Подставляем пределы.')],q,g)
    # Improper integrals: only positive divergence; ∞ is an explicit answer convention.
    if key=='def_improper_inf':
        converges=idx%2==0; f=a/x**(2 if converges else 1); F=-a/x if converges else a*s.log(x); ans=a if converges else s.oo
        ts=_grid(1,25,181); accum=F-F.subs(x,one)
        if verify: assert s.limit(accum,x,s.oo)==ans
        g={'kind':'improper','x':ts,'y':full_values(f,ts),'cutoffs':ts,'accumulated':full_values(accum,ts),'mode':'infinite','a':1}
        steps=[S('Заменяем бесконечную границу',rf'I=\lim_{{T\to+\infty}}\int_1^T {L(f)}\,dx','Исследуем предел обычных определённых интегралов.'),S('Вычисляем интеграл',rf'I=\lim_{{T\to+\infty}}\left[{L(F)}\right]_1^T','Находим первообразную и подставляем конечные границы.'),S('Переходим к пределу',rf'I=\lim_{{T\to+\infty}}\left({L(accum).replace("x","T")}\right)={L(ans)}','Предел конечен.' if converges else 'Логарифм растёт неограниченно.')]
        q=J(f,one,s.oo)
    elif key=='def_improper_break':
        converges=idx%2==0; f=a/s.sqrt(x) if converges else a/x; F=2*a*s.sqrt(x) if converges else a*s.log(x); ans=2*a if converges else s.oo; ts=list(reversed(_grid(.005,1,181))); accum=F.subs(x,one)-F
        if verify: assert s.limit(accum,x,0,dir='+')==ans
        xs=_grid(.005,1,181); g={'kind':'improper','x':xs,'y':full_values(f,xs),'cutoffs':ts,'accumulated':full_values(accum,ts),'mode':'endpoint','b':1}
        steps=[S('Особая точка',r'x=0,\qquad I=\lim_{\varepsilon\to0+}\int_\varepsilon^1 f(x)\,dx','В нуле подынтегральная функция не определена.'),S('Вычисляем на конечном отрезке',rf'\int_\varepsilon^1 {L(f)}\,dx=\left[{L(F)}\right]_\varepsilon^1','Используем первообразную только при x>0.'),S('Переходим к пределу',rf'I=\lim_{{\varepsilon\to0+}}\left({L(accum).replace("x",r"\varepsilon")}\right)={L(ans)}','Получили конечное число.' if converges else 'Получили положительную бесконечность.')]
        q=J(f,z,one)
    else:
        converges=idx%2==0
        f=a/s.sqrt(s.Abs(x)) if converges else a/x**2; ans=4*a if converges else s.oo
        ts=list(reversed(_grid(.01,1,181))); xs=_grid(-1,-.01,121)+[0.]+_grid(.01,1,121)
        accum=4*a*(1-s.sqrt(x)) if converges else 2*a*(1/x-1)
        if verify:
            if converges: assert s.limit(2*a*(1-s.sqrt(x)),x,0,dir='+')*2==ans
            else: assert s.limit(a/x-a,x,0,dir='+')==s.oo
        g={'kind':'improper','x':xs,'y':full_values(f,xs),'cutoffs':ts,'accumulated':full_values(accum,ts),'mode':'interior'}
        if converges:
            middle=S('Вычисляем каждую часть',rf'I_-=\lim_{{\varepsilon\to0+}}{2*a}(1-\sqrt{{\varepsilon}}),\quad I_+=\lim_{{\delta\to0+}}{2*a}(1-\sqrt{{\delta}})','На отрицательной полуоси |x|=−x; первообразная там −2a√(−x). На положительной — 2a√x.')
            final=S('Проверяем сходимость',rf'I_-={2*a},\quad I_+={2*a},\quad I={4*a}','Оба предела конечны, поэтому можно сложить их значения.')
        else:
            middle=S('Вычисляем каждую часть',rf'I_-=\lim_{{\varepsilon\to0+}}\left(\frac{{{a}}}{{\varepsilon}}-{a}\right),\quad I_+=\lim_{{\delta\to0+}}\left(\frac{{{a}}}{{\delta}}-{a}\right)','На обеих частях первообразная равна −a/x.')
            final=S('Проверяем сходимость',r'I_-=+\infty,\quad I_+=+\infty','Оба предела бесконечны, поэтому интеграл расходится.')
        steps=[S('Разбиваем в особой точке',rf'I=\lim_{{\varepsilon\to0+}}\int_{{-1}}^{{-\varepsilon}} {L(f)}\,dx+\lim_{{\delta\to0+}}\int_\delta^1 {L(f)}\,dx','Левый и правый пределы должны существовать независимо.'),middle,final]
        q=J(f,-one,one)
    return GeneratedTask(topic,diff,q,hint=hint,answer=ans,explanation=desc+' Если интеграл расходится к +∞, введи ∞.',graph=g,answer_latex=L(ans),steps=steps+[S('Ответ',L(ans),'Интеграл сходится.' if converges else 'Интеграл расходится; ∞ обозначает положительную расходимость.')])
