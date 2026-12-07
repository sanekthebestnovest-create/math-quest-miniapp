/* Math Quest · comfortable mobile math entry. No network or eval. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const input = $('answer-input');
  const preview = $('answer-preview-math');
  const status = $('answer-preview-status');
  const keys = $('math-keys');
  const toggle = $('math-keys-toggle');
  const clear = $('answer-clear');
  if (!input || !preview || !keys) return;

  const buttons = [
    ['x', 'x'], ['x²', '^2'], ['xⁿ', '^()'], ['eˣ', 'e^()'],
    ['√', 'sqrt()'], ['a/b', '@fraction'], ['( )', '()'], ['π', 'pi'],
    ['sin', 'sin()'], ['cos', 'cos()'], ['ln', 'ln()'], ['C', '+C'],
    ['+', '+'], ['−', '-'], ['×', '*'], ['÷', '/'],
    ['m', 'm'], ['p', 'p'], ['y', 'y'], ['∞', '∞'],
    ['arctan', 'atan()'], ['arcsin','asin()'], ['|x|','abs()'], ['tg', 'tan()'], ['←', '@left'], ['→', '@right'], ['⌫', '@backspace'], ['Очистить', '@clear']
  ];
  const funcs = new Set(['sin','cos','tan','tg','sqrt','exp','ln','log','abs','Abs','atan','arctan','arctg','asin','arcsin','acos','arccos','cot','ctg']);
  const names = new Set(['x','y','m','p','e','E','pi','C']);
  const latexNames = {x:'x',y:'y',m:'m',p:'p',e:'e',E:'e',C:'C',pi:'\\pi'};
  const opInfo = {'+':1,'-':1,'*':2,'/':2,'^':4};
  let debounce;
  const maxLength = Number(input.maxLength) || 120;

  function scan(text) {
    const str = text.replace(/[хурме]/g,c=>({х:'x',у:'y',р:'p',м:'m',е:'e'})[c]).replace(/[−–—]/g,'-').replace(/[×·⋅]/g,'*').replace(/÷/g,'/')
      .replace(/π/g,'pi').replace(/√(?=\s*\()/g,'sqrt').replace(/√\s*([xymp]|\d+(?:[.,]\d+)?)/g,'sqrt($1)')
      .replace(/²/g,'^2').replace(/³/g,'^3').replace(/ˣ/g,'^x')
      .replace(/¹/g,'^1').replace(/⁰/g,'^0').replace(/,/g,'.').replace(/\*\*/g,'^');
    const re = /\d+(?:\.\d+)?|arctan|arctg|arcsin|arccos|atan|asin|acos|sqrt|sin|cos|tan|tg|cot|ctg|exp|log|ln|abs|Abs|pi|[xympCeE]|[()+*/^-]/y;
    const out = [];
    for (let i=0; i<str.length;) {
      if (/\s/.test(str[i])) {i++; continue;}
      re.lastIndex = i;
      const match = re.exec(str);
      if (!match) throw new Error('Непонятный символ');
      out.push(match[0]);
      i = re.lastIndex;
    }
    const ends = t => t===')' || names.has(t) || /^\d/.test(t);
    const starts = t => t==='(' || names.has(t) || funcs.has(t) || /^\d/.test(t);
    const tokens=[];
    out.forEach((t, i) => {
      if (i && ends(out[i-1]) && starts(t)) tokens.push('*');
      tokens.push(t);
    });
    return tokens;
  }

  function toLatex(text) {
    const inf=text.trim().replace(/−/g,'-').replace(/\s/g,'');
    if (/^[+-]?(∞|inf|oo)$/.test(inf)) return (inf[0]==='-'?'-':'')+'\\infty';
    const t=scan(text);
    if (t.length===0) return null;
    if (t.length>75) throw new Error('Слишком длинный ответ');
    let i=0;
    const item=(latex,prec=8)=>({latex,prec});
    const wrap=(n,need)=>need ? '\\left('+n.latex+'\\right)' : n.latex;
    function prefix(depth) {
      if (depth>22) throw new Error('Слишком много скобок');
      const token=t[i++];
      if (!token) throw new Error('Продолжи выражение');
      if (/^\d/.test(token)) return item(token.replace('.', '{,}'));
      if (names.has(token)) return item(latexNames[token]);
      if (token==='(') {
        const inner=expr(0,depth+1);
        if (t[i++]!==')') throw new Error('Добавь закрывающую скобку');
        return item('\\left('+inner.latex+'\\right)');
      }
      if (token==='+' || token==='-') {
        const n=expr(3,depth+1);
        return item(token + wrap(n,n.prec<3),3);
      }
      if (funcs.has(token)) {
        if (t[i++]!=='(') throw new Error('Добавь скобки после функции');
        const arg=expr(0,depth+1);
        if (t[i++]!==')') throw new Error('Закрой скобку функции');
        if (token==='sqrt') return item('\\sqrt{'+arg.latex+'}');
        const func=({tg:'tan',ctg:'cot',Abs:'abs',atan:'arctan',arctg:'arctan',asin:'arcsin',acos:'arccos'})[token] || token;
        if (func==='abs') return item('\\left|'+arg.latex+'\\right|');
        if (func==='exp') return item('e^{'+arg.latex+'}');
        return item('\\'+(func==='log'?'ln':func)+'\\left('+arg.latex+'\\right)');
      }
      throw new Error('Проверь запись');
    }
    function expr(minPrec,depth=0) {
      let left=prefix(depth);
      while (i<t.length) {
        const op=t[i], p=opInfo[op];
        if (p===undefined || p<minPrec) break;
        i++;
        const right=expr(op==='^'?p:p+1,depth+1);
        if (op==='/') left=item('\\frac{'+left.latex+'}{'+right.latex+'}',p);
        else if (op==='^') left=item(wrap(left,left.prec<p)+'^{'+right.latex+'}',p);
        else if (op==='*') {
          const needDot=/^\d/.test(right.latex) && /^\d/.test(left.latex);
          left=item(wrap(left,left.prec<p)+(needDot?'\\cdot ':'\\,')+wrap(right,right.prec<p),p);
        } else left=item(wrap(left,left.prec<p)+' '+op+' '+wrap(right,right.prec<(op==='-'?p+1:p)),p);
      }
      return left;
    }
    const result=expr(0);
    if (i!==t.length) throw new Error('Проверь знаки и скобки');
    return result.latex;
  }

  let previousTypeset=Promise.resolve();
  function refresh() {
    clearTimeout(debounce);
    const value=input.value.trim();
    if (!value) {
      preview.textContent='Твоя формула появится здесь';
      preview.classList.add('empty');
      status.textContent='Можно использовать клавиатуру ниже или обычный ввод';
      return;
    }
    preview.classList.remove('empty');
    try {
      const tex=toLatex(value);
      status.textContent='Так выглядит твой ответ';
      debounce=setTimeout(() => {
        previousTypeset=previousTypeset.catch(()=>{}).then(async()=>{
          if (!document.contains(preview)) return;
          if (!window.MathJax?.typesetPromise) { preview.textContent=value; return; }
          window.MathJax.typesetClear?.([preview]);
          preview.textContent='\\['+tex+'\\]';
          await window.MathJax.typesetPromise([preview]);
        });
      },130);
    } catch (err) {
      preview.textContent=value;
      status.textContent='Формула ещё не закончена — продолжай ввод';
    }
  }

  function edit(piece) {
    if (input.disabled) return;
    const start=input.selectionStart ?? input.value.length;
    const end=input.selectionEnd ?? input.value.length;
    let a=start,b=end,value=piece,offset;
    if (piece==='@left' || piece==='@right') {
      const pos=piece==='@left'?Math.max(start-1,0):Math.min(end+1,input.value.length);
      input.focus(); input.setSelectionRange(pos,pos);return;
    }
    if (piece==='@clear') {input.value='';input.focus();input.dispatchEvent(new Event('input',{bubbles:true}));return;}
    if (piece==='@fraction') {
      const selected=input.value.slice(start,end);
      value='('+selected+')/()';
      offset=selected?value.length-1:1;
    } else if (piece==='@backspace') {
      if (start===end && start>0) a=start-1;
      value=''; offset=0;
    } else if (piece.endsWith('()')) {
      const selected=input.value.slice(start,end);
      value=piece.slice(0,-1)+selected+')';
      offset=selected?value.length:value.length-1;
    } else if (piece==='()') {
      value='('+input.value.slice(start,end)+')';offset=end>start?value.length:1;
    } else offset=value.length;
    const updated=input.value.slice(0,a)+value+input.value.slice(b);
    if (updated.length>maxLength) return;
    input.value=updated;
    const cursor=a+offset;
    input.focus({preventScroll:true});
    input.setSelectionRange(cursor,cursor);
    input.dispatchEvent(new Event('input',{bubbles:true}));
  }

  for (const [label,value] of buttons) {
    const b=document.createElement('button');
    b.type='button';b.textContent=label;
    b.dataset.key=value;
    b.className=value.startsWith('@')?'key-action':'math-key';
    b.setAttribute('aria-label',label==='⌫'?'Удалить символ':label==='←'?'Курсор влево':label==='→'?'Курсор вправо':label);
    b.addEventListener('pointerdown',e=>e.preventDefault());
    b.addEventListener('click',()=>edit(value));
    keys.append(b);
  }
  input.addEventListener('input',refresh);
  clear?.addEventListener('click',()=>edit('@clear'));
  toggle?.addEventListener('click',()=>{
    const hidden=keys.classList.toggle('hidden');
    toggle.textContent=hidden?'Показать кнопки':'Скрыть кнопки';
    toggle.setAttribute('aria-expanded',String(!hidden));
  });
  function setTopic(topic) {
    keys.querySelectorAll('button').forEach(b => {
      const k=b.dataset.key;
      b.classList.toggle('hidden', (['m','p','y'].includes(k) && topic!=='partial') || (k==='∞' && topic!=='limit') || (['atan()','asin()'].includes(k) && topic!=='integral' && topic!=='derivative'));
    });
  }
  window.MathQuestMathInput={refresh,toLatex,setTopic};
  setTopic('derivative');
  refresh();
})();
