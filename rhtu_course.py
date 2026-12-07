"""Авторские варианты по темам пособий РХТУ (2013, гл.1; 2011, гл.1 §2).
Не является электронной копией задачника. Интегралы — авторские задания
по теоретическому пособию РХТУ 2012, глава 2.
"""
from __future__ import annotations
import math
import random
import sympy as s
from math_engine import X, GeneratedTask, _graph, _grid, _values
from rhtu_integrals import EXTRA_SECTIONS, make_extra

VARIANTS = 12
VERIFY = False
# id: тема, название, ориентир в пособии, сложность, подсказка
SECTIONS = {
 'lim_direct': ('limit','Подстановка','2013 · гл. 1, §1','easy','Подставь предельное значение аргумента; проверь знаменатель.'),
 'lim_factor': ('limit','Неопределённость 0/0: разложение','2013 · гл. 1, §1','medium','Выдели общий множитель и сократи при x ≠ a.'),
 'lim_radical': ('limit','Иррациональность: сопряжённое','2013 · гл. 1, §1','medium','Домножь числитель и знаменатель на сопряжённое выражение.'),
 'lim_infinity': ('limit','∞/∞: старшие степени','2013 · гл. 1, §1','medium','Раздели числитель и знаменатель на старшую степень x.'),
 'lim_difference': ('limit','∞−∞: разность корней','2013 · гл. 1, §1','hard','Избавься от разности корней умножением на сопряжённое.'),
 'lim_unbounded': ('limit','Бесконечный предел','2013 · гл. 1, §1','medium','Учитывай знак числителя и квадрат в знаменателе. Ответ может быть ∞.'),
 'lim_trig': ('limit','Первый замечательный предел','2013 · гл. 1, §2','medium','Используй sin(t)/t → 1 при t → 0.'),
 'lim_cos': ('limit','Тригонометрические преобразования','2013 · гл. 1, §2','hard','Используй 1−cos(t)=2sin²(t/2).'),
 'lim_e': ('limit','Второй замечательный предел','2013 · гл. 1, §2','hard','Сведи выражение к (1+1/t)^t при t → +∞.'),
 'lim_hopital': ('limit','Правило Лопиталя','2013 · гл. 1, §10','hard','Проверь форму 0/0; дифференцируй числитель и знаменатель раздельно.'),
 'der_sum': ('derivative','Табличные производные и сумма','2013 · гл. 1, §4','easy','Дифференцируй каждое слагаемое отдельно.'),
 'der_product': ('derivative','Произведение функций','2013 · гл. 1, §4','medium','Применяй (uv)′=u′v+uv′.'),
 'der_quotient': ('derivative','Частное функций','2013 · гл. 1, §4','hard','Применяй (u/v)′=(u′v−uv′)/v².'),
 'der_chain': ('derivative','Сложная функция','2013 · гл. 1, §5','medium','Найди производную внешней и умножь на производную внутренней.'),
 'der_second': ('derivative','Производная второго порядка','2013 · гл. 1, §9','hard','Сначала найди y′, затем (y′)′.'),
 'int_sum': ('integral','Разложение на слагаемые','2012 · гл. 2, §1, §2 п. 1','easy','Интегрируй каждое слагаемое отдельно.'),
 'int_substitution': ('integral','Подстановка','2012 · гл. 2, §2, п. 2','medium','Выбери внутреннее выражение t; найди dt.'),
 'int_parts': ('integral','Интегрирование по частям','2012 · гл. 2, §2, п. 3','hard','Выбери u=x, остальную часть — dv.'),
 'int_rational': ('integral','Рациональные дроби','2012 · гл. 2, §2, п. 4','hard','Раздели числитель на части; вспомни интеграл 1/(1+x²).'),
 'int_trig': ('integral','Тригонометрические выражения','2012 · гл. 2, §2, п. 5','medium','Понизь степень синуса формулой sin²t=(1−cos 2t)/2.'),
 'int_root': ('integral','Иррациональные выражения','2012 · гл. 2, §2, п. 6','medium','Подставь t=x²+a и используй dt=2x dx.'),
 'int_definite': ('definite','Определённый интеграл','2012 · гл. 2, §3, п. 3','medium','Найди первообразную, затем F(b)−F(a).'),
 'part_first': ('partial','Частные производные первого порядка','2011 · гл. 1, §2, п. 1','easy','Вторая переменная считается постоянной.'),
 'part_chain': ('partial','Частные производные сложной функции','2011 · гл. 1, §2, п. 1, 3','medium','Используй правило цепочки, фиксируя другую переменную.'),
 'part_second': ('partial','Частные производные второго порядка','2011 · гл. 1, §2, п. 6','hard','Дифференцируй дважды по указанной переменной.'),
 'part_mixed': ('partial','Смешанные частные производные','2011 · гл. 1, §2, п. 6','hard','Сначала дифференцируй по первой указанной переменной, потом по второй.'),
}

SECTIONS.update(EXTRA_SECTIONS)

def catalog():
    return [{'id':k,'topic':v[0],'title':v[1],'source':v[2],'difficulty':v[3],'variants':VARIANTS} for k,v in SECTIONS.items()]

def L(z): return s.latex(z)
def step(title, latex, note): return {'title':title,'latex':latex,'note':note}
def limtex(expr, at=0): return rf'\lim_{{x\to {L(at)}}}\left({L(expr)}\right)'
def inttex(expr): return rf'\int\!\left({L(expr)}\right)\,dx'
def D(expr,var=X): return rf'\frac{{d}}{{d{L(var)}}}\left({L(expr)}\right)'
def P(expr,var): return rf'\frac{{\partial}}{{\partial {L(var)}}}\left({L(expr)}\right)'

def limit_graph(key, expr, point, expected):
    if point == s.oo:
        xs=_grid(0.5,60,241)
        return {'kind':'limit','x':xs,'y':_values(expr,xs),'at':'inf',
                'limit':float(expected) if expected.is_finite else None}
    centre=float(point)
    radius=3.0
    if key in ('lim_trig','lim_cos','lim_hopital'):
        radius=0.12  # close enough to zero to avoid other poles and to illustrate the local limit
    xs=_grid(centre-radius,centre+radius,281)
    distances=[radius*(0.015+0.85*(1-i/95)**2) for i in range(96)]
    g={'kind':'limit','x':xs,'y':_values(expr,xs),'at':centre,
       'limit':float(expected) if expected.is_finite else None,
       'defined_at':expr.subs(X,point).is_finite is True,
       'approach':distances,'left_values':_values(expr,[centre-d for d in distances]),
       'right_values':_values(expr,[centre+d for d in distances])}
    if expected in (s.oo,-s.oo): g['infinite_sign']=1 if expected==s.oo else -1
    return g

def limit_task(key, expr, point, ans, steps, question=None):
    topic,title,source,diff,hint=SECTIONS[key]
    if VERIFY:
        assert s.simplify(s.limit(expr,X,point,dir='+')-ans)==0 or s.limit(expr,X,point,dir='+')==ans, (key,expr,ans)
        if point!=s.oo:
            assert s.simplify(s.limit(expr,X,point,dir='-')-ans)==0 or s.limit(expr,X,point,dir='-')==ans, (key,expr,ans)
    return GeneratedTask(topic,diff,question or limtex(expr,point),ans,hint,
        'Решение: '+title+'. '+source+'. Авторский вариант.',limit_graph(key,expr,point,ans),L(ans),
        steps+[step('Ответ',limtex(expr,point)+'='+L(ans),'Запиши полученное значение предела.')])

def derivative_task(key,expr,ans,steps,order=1):
    topic,title,source,diff,hint=SECTIONS[key]
    symbol="y'" if order==1 else "y''"
    # Для второго порядка касательная строится к y′, а её наклон равен y″.
    g=_graph('derivative',expr if order==1 else s.diff(expr,X)); g['curve_label']='y′(x)' if order==2 else 'y(x)'; g['slope_label']=symbol if order==1 else 'y″(x)'
    return GeneratedTask(topic,diff,rf'y={L(expr)},\qquad {symbol}=\;?',ans,hint,
        'Решение: '+title+'. '+source+'. Авторский вариант.',g,L(ans),
        steps+[step('Ответ',symbol+'='+L(ans),'Записываем производную в окончательном виде.')])

def integral_task(key,expr,F,steps,lo=None,hi=None):
    topic,title,source,diff,hint=SECTIONS[key]
    if VERIFY:
        assert s.simplify(s.diff(F,X)-expr)==0, (key,expr,F)
    if lo is None:
        ans=F; q=inttex(expr); graph=_graph('integral',expr,F); answer=L(F)+'+C'; final=step('Ответ',q+'='+answer,'C — произвольная постоянная.')
    else:
        ans=s.simplify(F.subs(X,hi)-F.subs(X,lo)); q=rf'\int_{{{L(lo)}}}^{{{L(hi)}}}\!\left({L(expr)}\right)\,dx'; graph=_graph('definite',expr,F,lo,hi); answer=L(ans); final=step('Ответ',q+'='+answer,'Это ориентированная площадь; ниже оси OX вклад отрицательный.')
    return GeneratedTask(topic,diff,q,ans,hint,'Решение: '+title+'. '+source+'. Авторский вариант.',graph,answer,steps+[final])

def partial_graph(expr, variables, order, chosen):
    # A family of slices; for second derivatives draw the first derivative surface's slice.
    v=order[-1]; fixed=next(z for z in variables if z!=v)
    base=s.diff(expr,order[0]) if len(order)==2 else expr
    derivative=s.diff(base,v)
    xs=_grid(-2,2,121); fixeds=_grid(-2,2,17)
    ys=[_values(base.subs(fixed,t).subs(v,X),xs) for t in fixeds]
    slopes=[_values(derivative.subs(fixed,t).subs(v,X),xs) for t in fixeds]
    return {'kind':'partial','x':xs,'y':ys[len(fixeds)//2], 'dy':slopes[len(fixeds)//2],
            'fixed':fixeds,'slices':ys,'slopes':slopes,'var':str(v),'fixed_var':str(fixed),
            'curve_label':('f' if len(order)==1 else '∂f/∂'+str(order[0])),'slope_label':'частная производная'}

def partial_task(key, idx):
    topic,title,source,diff,hint=SECTIONS[key]
    a=s.Integer(idx+2); b=s.Integer(2+idx%4)
    u,v=s.symbols('m p' if idx%2==0 else 'x y',real=True)
    chosen=u if idx%4<2 else v; other=v if chosen==u else u
    if key=='part_first': expr=a*u**3*v+b*u*v**2+5*other; order=[chosen]
    elif key=='part_chain': expr=s.sin(a*u+b*v)+u*v**2 if idx%2==0 else s.exp(u+b*v)+a*u*v; order=[chosen]
    elif key=='part_second': expr=a*u**3*v**2+b*u*v**3+u**2+v**2; order=[chosen,chosen]
    else: expr=a*u**2*v**3+b*u*v+s.cos(u+v); order=[chosen,other]
    ans=s.diff(expr,*order)
    if len(order)==1: lhs=rf'\frac{{\partial f}}{{\partial {L(chosen)}}}'
    elif order[0]==order[1]: lhs=rf'\frac{{\partial^2 f}}{{\partial {L(chosen)}^2}}'
    else: lhs=rf'\frac{{\partial}}{{\partial {L(order[1])}}}\left(\frac{{\partial f}}{{\partial {L(order[0])}}}\right)'
    first=s.diff(expr,order[0]); note=f'При дифференцировании по {order[0]} переменная {other} считается постоянной.'
    steps=[step('Фиксируем вторую переменную',rf'{L(other)}=\mathrm{{const}}',note)]
    if key=='part_chain':
        inner=a*u+b*v if idx%2==0 else u+b*v
        outer=s.cos(inner) if idx%2==0 else s.exp(inner)
        rem=u*v**2 if idx%2==0 else a*u*v
        steps.append(step('Правило цепочки',rf'\frac{{\partial}}{{\partial {L(chosen)}}}({L(expr)})={L(outer)}\cdot {L(s.diff(inner,chosen))}+{L(s.diff(rem,chosen))}','Дифференцируем внешнюю функцию и внутреннее выражение, затем добавляем производную оставшегося слагаемого.'))
    else:
        terms=s.Add.make_args(expr)
        steps.append(step('Дифференцируем слагаемые', '+'.join(P(t,order[0]) for t in terms)+'='+L(first),'Коэффициенты и вторая переменная при этом постоянны.'))
    steps.append(step('Первая частная производная',rf'\frac{{\partial f}}{{\partial {L(order[0])}}}={L(first)}','Собираем полученные слагаемые.'))
    if len(order)==2:
        steps.append(step('Дифференцируем повторно',P(first,order[1])+'='+L(ans),f'Теперь переменная {order[1]} меняется, другая фиксирована.'))
    if key=='part_mixed': steps.append(step('Проверяем порядок',rf'\frac{{\partial}}{{\partial {L(chosen)}}}\left(\frac{{\partial f}}{{\partial {L(other)}}}\right)={L(s.diff(expr,other,chosen))}','Здесь смешанные производные непрерывны и совпадают.'))
    steps.append(step('Ответ',lhs+'='+L(ans),'Запиши только выражение справа от знака равенства.'))
    return GeneratedTask(topic,diff,rf'\begin{{gathered}} f({L(u)},{L(v)})={L(expr)}\\ {lhs}=\;?\end{{gathered}}',ans,hint,'Решение: '+title+'. '+source+'. Авторский вариант.',partial_graph(expr,(u,v),order,chosen),L(ans),steps)

def make_course_task(key, idx=None):
    if key not in SECTIONS: raise ValueError('Неизвестный раздел РХТУ.')
    if idx is None: idx=random.randrange(VARIANTS)
    if type(idx) is not int or not 0<=idx<VARIANTS: raise ValueError('Неизвестный номер варианта.')
    if key in EXTRA_SECTIONS: return make_extra(key,idx,verify=VERIFY)
    a=s.Integer(idx+2); b=s.Integer(2+idx%4); x=X; Z=s.Integer(0)
    if key.startswith('part_'): return partial_task(key,idx)
    if key=='lim_direct':
        expr=(a*x**2+b*x+1)/(x**2+2); point=s.Integer(1); ans=expr.subs(x,point)
        return limit_task(key,expr,point,ans,[step('Проверяем знаменатель',L((x**2+2).subs(x,point))+'\\ne 0','В точке x=1 знаменатель не обращается в ноль.'),step('Подставляем x=1',rf'\frac{{{a}\cdot 1^2+{b}\cdot 1+1}}{{1^2+2}}={L(ans)}','Функция непрерывна в точке, поэтому достаточно подстановки.')])
    if key=='lim_factor':
        point=b; num=s.expand((x-b)*(a*x+1)); den=s.expand((x-b)*(x+2)); expr=num/den; reduced=(a*x+1)/(x+2); ans=reduced.subs(x,point)
        return limit_task(key,expr,point,ans,[step('Вид неопределённости',rf'\frac{{{L(num.subs(x,point))}}}{{{L(den.subs(x,point))}}}=\left[\frac00\right]','Прямая подстановка даёт неопределённость.'),step('Разлагаем и сокращаем',rf'\frac{{({L(x-b)})({L(a*x+1)})}}{{({L(x-b)})({L(x+2)})}}={L(reduced)}','Сокращаем общий множитель только при x≠'+str(point)+'.'),step('Подставляем',limtex(reduced,point)+'='+L(ans),'Теперь знаменатель отличен от нуля.')])
    if key=='lim_radical':
        expr=(s.sqrt(a*a+x)-a)/x; reduced=1/(s.sqrt(a*a+x)+a); ans=1/(2*a)
        return limit_task(key,expr,Z,ans,[step('Вид неопределённости',r'\left[\frac{0}{0}\right]','Числитель и знаменатель стремятся к нулю.'),step('Домножаем на сопряжённое',rf'\frac{{({L(s.sqrt(a*a+x)-a)})({L(s.sqrt(a*a+x)+a)})}}{{x({L(s.sqrt(a*a+x)+a)})}}={L(reduced)}','Разность квадратов равна x; сокращаем x≠0.'),step('Подставляем',limtex(reduced)+'='+L(ans),'Знаменатель стремится к удвоенному числу '+str(a)+'.')])
    if key=='lim_infinity':
        expr=(a*x**3+b*x+1)/(b*x**3+x**2+2); ans=a/b
        return limit_task(key,expr,s.oo,ans,[step('Вид неопределённости',r'\left[\frac{\infty}{\infty}\right]','Оба многочлена растут без ограничения.'),step('Делим на старшую степень',rf'\frac{{{a}+\frac{{{b}}}{{x^2}}+\frac1{{x^3}}}}{{{b}+\frac1x+\frac2{{x^3}}}}','Делим каждое слагаемое на x³.'),step('Вычисляем предел',rf'\frac{{{a}+0+0}}{{{b}+0+0}}={L(ans)}','Обратные степени x стремятся к нулю.')])
    if key=='lim_difference':
        expr=s.sqrt(x*x+a*x+b)-x; ans=a/2
        return limit_task(key,expr,s.oo,ans,[step('Вид неопределённости',r'[\infty-\infty]','Нельзя просто вычитать две бесконечно большие величины.'),step('Домножаем на сопряжённое',rf'\frac{{{L(a*x+b)}}}{{{L(s.sqrt(x*x+a*x+b)+x)}}}','В числителе получаем разность квадратов.'),step('Делим на x',rf'\frac{{{a}+\frac{{{b}}}x}}{{\sqrt{{1+\frac{{{a}}}x+\frac{{{b}}}{{x^2}}}}+1}}\longrightarrow {L(ans)}','При x→+∞ величина x положительна, поэтому √(x²)=x.')])
    if key=='lim_unbounded':
        expr=(a+x*x)/x**2; ans=s.oo
        return limit_task(key,expr,Z,ans,[step('Определяем знак',rf'{L(a+x*x)}\to {a}>0,\quad x^2\to 0^+','Числитель стремится к положительному числу, знаменатель — к нулю справа.'),step('Оба односторонних предела',r'\lim_{x\to0-}f(x)=\lim_{x\to0+}f(x)=+\infty','С обеих сторон значения положительны и неограниченно возрастают.')])
    if key=='lim_trig':
        b=a+1; expr=s.sin(a*x)/s.sin(b*x); ans=a/b
        return limit_task(key,expr,Z,ans,[step('Вид неопределённости',r'\left[\frac{0}{0}\right]','Синусы стремятся к нулю.'),step('Выделяем замечательные пределы',rf'\frac{{\sin({a}x)}}{{{a}x}}\cdot\frac{{{b}x}}{{\sin({b}x)}}\cdot\frac{{{a}}}{{{b}}}','Вводим аргументы синусов в числители и знаменатели.'),step('Используем sin(t)/t → 1',rf'1\cdot 1\cdot\frac{{{a}}}{{{b}}}={L(ans)}','Оба тригонометрических множителя стремятся к единице.')])
    if key=='lim_cos':
        expr=(1-s.cos(a*x))/(b*x*x); ans=a*a/(2*b)
        return limit_task(key,expr,Z,ans,[step('Вид неопределённости',r'\left[\frac{0}{0}\right]','При x→0 косинус стремится к единице.'),step('Понижаем степень',rf'1-\cos({a}x)=2\sin^2\left(\frac{{{a}x}}2\right)','Используем тригонометрическое тождество.'),step('Выделяем замечательный предел',rf'\frac{{{a*a}}}{{{2*b}}}\left(\frac{{\sin({a}x/2)}}{{{a}x/2}}\right)^2\longrightarrow {L(ans)}','Квадрат отношения стремится к единице.')])
    if key=='lim_e':
        a=s.Integer(1+idx%3); b=s.Integer(1+idx//3); expr=(1+a/x)**(x/b); ans=s.exp(a/b)
        return limit_task(key,expr,s.oo,ans,[step('Вид неопределённости',r'[1^\infty]','Основание стремится к единице, показатель — к бесконечности.'),step('Вводим t=x/a',rf't=\frac x{{{a}}},\quad \left(1+\frac1t\right)^{{t\cdot {L(a/b)}}}','При x→+∞ также t→+∞.'),step('Используем второй замечательный предел',rf'\left[\lim_{{t\to+\infty}}\left(1+\frac1t\right)^t\right]^{{{L(a/b)}}}={L(ans)}','Предельное значение основания равно e.')])
    if key=='lim_hopital':
        num=s.exp(a*x)-1-a*x; den=b*x*x; expr=num/den; ans=a*a/(2*b)
        return limit_task(key,expr,Z,ans,[step('Вид неопределённости',r'\left[\frac{0}{0}\right]','Числитель и знаменатель стремятся к нулю; производная знаменателя ненулевая при x≠0.'),step('Первое применение Лопиталя',limtex(s.diff(num,x)/s.diff(den,x))+'=\\left[\\frac{0}{0}\\right]','После дифференцирования снова получаем 0/0.'),step('Второе применение Лопиталя',limtex(s.diff(num,x,2)/s.diff(den,x,2))+'='+L(ans),'Производные второго порядка дают определённый предел.')])
    if key=='der_sum':
        expr=a*x**4-b*x**2+3*x+1; ans=s.diff(expr,x)
        return derivative_task(key,expr,ans,[step('Правило суммы',D(expr)+'='+D(a*x**4)+'-'+D(b*x**2)+'+'+D(3*x)+'+'+D(1),'Производная суммы равна сумме производных.'),step('Табличные формулы',rf'(x^n)\prime=nx^{{n-1}},\quad (C)\prime=0','Применяем правило степени и производную постоянной.'),step('Упрощаем',L(4*a*x**3)+'-'+L(2*b*x)+'+3='+L(ans),'Собираем результат.')])
    if key in ('der_product','der_quotient'):
        u=a*x**2+2*a+1 if key=='der_quotient' else a*x**2+b; v=s.sin(b*x) if key=='der_product' else x*x+1; expr=u*v if key=='der_product' else u/v; ans=s.diff(expr,x)
        rule=r'(uv)\prime=u\prime v+uv\prime' if key=='der_product' else r'\left(\frac uv\right)\prime=\frac{u\prime v-uv\prime}{v^2}'
        return derivative_task(key,expr,ans,[step('Выделяем функции',rf'u={L(u)},\quad v={L(v)}','Обозначаем две части исходного выражения.'),step('Находим производные',rf'u\prime={L(s.diff(u,x))},\quad v\prime={L(s.diff(v,x))}','Дифференцируем каждую функцию.'),step('Подставляем в правило',rule+'='+L(ans),'Подставляем найденные производные, сохраняя исходные множители.')])
    if key=='der_chain':
        u=a*x*x+b*x+1; expr=s.sin(u) if idx%2==0 else s.exp(u); ans=s.diff(expr,x); outer=s.cos(u) if idx%2==0 else s.exp(u)
        return derivative_task(key,expr,ans,[step('Внутренняя функция',rf'u={L(u)},\quad u\prime={L(s.diff(u,x))}','Отделяем внутреннее выражение.'),step('Внешняя функция',r'\frac{dy}{du}='+ (r'\cos u' if idx%2==0 else 'e^u'),'Используем табличную производную.'),step('Правило цепочки',rf'y\prime={L(outer)}\cdot({L(s.diff(u,x))})={L(ans)}','Умножаем внешнюю производную на внутреннюю.')])
    if key=='der_second':
        expr=a*x**4+b*x**3+s.sin(x); first=s.diff(expr,x); ans=s.diff(first,x)
        return derivative_task(key,expr,ans,[step('Первая производная',D(expr)+'='+L(first),'Применяем правило суммы и табличные производные.'),step('Повторное дифференцирование',D(first)+'='+L(ans),'Дифференцируем уже найденную производную.')],2)
    if key=='int_sum':
        expr=a*x**3+b*x-2; F=a*x**4/4+b*x*x/2-2*x
        return integral_task(key,expr,F,[step('Линейность интеграла',rf'{a}\int x^3dx+{b}\int x\,dx-2\int dx','Разделяем сумму на три интеграла.'),step('Табличный интеграл',r'\int x^n dx=\frac{x^{n+1}}{n+1}+C,\quad n\ne-1','Увеличиваем степень и делим на новую степень.'),step('Собираем результат',L(F)+'+C','Объединяем постоянные интегрирования.')])
    if key=='int_substitution':
        u=x*x+b; expr=a*x*s.cos(u); F=a*s.sin(u)/2
        return integral_task(key,expr,F,[step('Подстановка',rf't={L(u)},\quad dt=2x\,dx','Внутреннее выражение обозначаем t.'),step('Новый интеграл',rf'\frac{{{a}}}2\int\cos t\,dt={L(a/2)}\sin t+C','Заменяем x dx на dt/2 и используем таблицу.'),step('Обратная подстановка',L(F)+'+C','Возвращаемся к переменной x.')])
    if key=='int_parts':
        expr=a*x*s.exp(b*x); v=a*s.exp(b*x)/b; F=x*v-v/b
        return integral_task(key,expr,F,[step('Выбираем u и dv',rf'u=x,\quad dv={L(a*s.exp(b*x))}\,dx','При дифференцировании x упрощается.'),step('Находим du и v',rf'du=dx,\quad v={L(v)}','Интегрируем экспоненту.'),step('Применяем формулу',rf'\int u\,dv=uv-\int v\,du={L(x*v)}-\int {L(v)}\,dx','Второй интеграл — табличный.'),step('Интегрируем остаток',L(F)+'+C','Учитываем коэффициент внутри экспоненты.')])
    if key=='int_rational':
        expr=(a*x+b)/(1+x*x); F=a*s.log(1+x*x)/2+b*s.atan(x)
        return integral_task(key,expr,F,[step('Разбиваем дробь',rf'{L(a*x/(1+x*x))}+{L(b/(1+x*x))}','Два слагаемых имеют одинаковый знаменатель.'),step('Первая часть',rf't=1+x^2,\quad dt=2x\,dx,\quad {L(a/2)}\int\frac{{dt}}t={L(a/2)}\ln t+C','t всегда положительно.'),step('Вторая часть',rf'{b}\int\frac{{dx}}{{1+x^2}}={b}\arctan x+C','Используем табличную первообразную арктангенса.'),step('Собираем',L(F)+'+C','Возвращаем t=1+x².')])
    if key=='int_trig':
        expr=a*s.sin(b*x)**2; F=a*x/2-a*s.sin(2*b*x)/(4*b)
        return integral_task(key,expr,F,[step('Понижение степени',rf'\sin^2({b}x)=\frac{{1-\cos({2*b}x)}}2','Применяем формулу двойного угла.'),step('Разделяем интеграл',rf'\frac{{{a}}}2\int dx-\frac{{{a}}}2\int\cos({2*b}x)\,dx','Интегрируем два слагаемых.'),step('Табличные интегралы',L(F)+'+C','В интеграле косинуса делим на коэффициент при x.')])
    if key=='int_root':
        expr=a*x/s.sqrt(x*x+b); F=a*s.sqrt(x*x+b)
        return integral_task(key,expr,F,[step('Подстановка',rf't={L(x*x+b)},\quad dt=2x\,dx','Выражение под корнем обозначаем t>0.'),step('Степенной интеграл',rf'\frac{{{a}}}2\int t^{{-1/2}}dt={a}\sqrt t+C','Увеличиваем степень на 1 и делим на 1/2.'),step('Обратная подстановка',L(F)+'+C','Возвращаем исходную переменную.')])
    if key=='int_definite':
        # Moderate values keep the full accumulated-area curve within plotting limits.
        expr=a*x*x-b*x; F=a*x**3/3-b*x*x/2; lo=s.Integer(-1); hi=s.Integer(2); ans=s.simplify(F.subs(x,hi)-F.subs(x,lo))
        return integral_task(key,expr,F,[step('Первообразная',rf'F(x)={L(F)}','Интегрируем по таблице.'),step('Формула Ньютона — Лейбница',rf'\left[{L(F)}\right]_{{{lo}}}^{{{hi}}}=F({hi})-F({lo})','Подставляем верхнюю и нижнюю границы.'),step('Вычисляем',rf'\left({L(F.subs(x,hi))}\right)-\left({L(F.subs(x,lo))}\right)={L(ans)}','Вычитаем значение в нижней границе.')],lo,hi)
    raise ValueError('Неизвестный раздел.')


def make_partial(difficulty):
    key={'easy':'part_first','medium':'part_chain','hard':random.choice(['part_second','part_mixed'])}[difficulty]
    return make_course_task(key)
