(() => {
  'use strict';
  const tg = window.Telegram?.WebApp;
  try { tg?.ready(); tg?.expand(); } catch (e) { console.debug(e); }
  const initData = tg?.initData || '';
  const state = {topic: 'derivative', difficulty: 'easy', task: null, profile: null, solutionReady: false,
    dailyDate: '', solution: null, visibleSteps: 0, solutionTab: 'steps', lessonFilter: 'all', course: null, rhtuFilter: 'limit', selectedSection: null, rhtuReturn: 'home'};
  const $ = id => document.getElementById(id);
  const TOPIC_NAMES = {derivative: 'Производные', integral: 'Первообразные', definite: 'Определённые интегралы', limit: 'Пределы', partial: 'Частные производные'};
  const COURSE_SECTIONS = [{"id": "lim_direct", "topic": "limit", "title": "Подстановка", "source": "2013 · гл. 1, §1", "difficulty": "easy", "variants": 12}, {"id": "lim_factor", "topic": "limit", "title": "Неопределённость 0/0: разложение", "source": "2013 · гл. 1, §1", "difficulty": "medium", "variants": 12}, {"id": "lim_radical", "topic": "limit", "title": "Иррациональность: сопряжённое", "source": "2013 · гл. 1, §1", "difficulty": "medium", "variants": 12}, {"id": "lim_infinity", "topic": "limit", "title": "∞/∞: старшие степени", "source": "2013 · гл. 1, §1", "difficulty": "medium", "variants": 12}, {"id": "lim_difference", "topic": "limit", "title": "∞−∞: разность корней", "source": "2013 · гл. 1, §1", "difficulty": "hard", "variants": 12}, {"id": "lim_unbounded", "topic": "limit", "title": "Бесконечный предел", "source": "2013 · гл. 1, §1", "difficulty": "medium", "variants": 12}, {"id": "lim_trig", "topic": "limit", "title": "Первый замечательный предел", "source": "2013 · гл. 1, §2", "difficulty": "medium", "variants": 12}, {"id": "lim_cos", "topic": "limit", "title": "Тригонометрические преобразования", "source": "2013 · гл. 1, §2", "difficulty": "hard", "variants": 12}, {"id": "lim_e", "topic": "limit", "title": "Второй замечательный предел", "source": "2013 · гл. 1, §2", "difficulty": "hard", "variants": 12}, {"id": "lim_hopital", "topic": "limit", "title": "Правило Лопиталя", "source": "2013 · гл. 1, §10", "difficulty": "hard", "variants": 12}, {"id": "der_sum", "topic": "derivative", "title": "Табличные производные и сумма", "source": "2013 · гл. 1, §4", "difficulty": "easy", "variants": 12}, {"id": "der_product", "topic": "derivative", "title": "Произведение функций", "source": "2013 · гл. 1, §4", "difficulty": "medium", "variants": 12}, {"id": "der_quotient", "topic": "derivative", "title": "Частное функций", "source": "2013 · гл. 1, §4", "difficulty": "hard", "variants": 12}, {"id": "der_chain", "topic": "derivative", "title": "Сложная функция", "source": "2013 · гл. 1, §5", "difficulty": "medium", "variants": 12}, {"id": "der_second", "topic": "derivative", "title": "Производная второго порядка", "source": "2013 · гл. 1, §9", "difficulty": "hard", "variants": 12}, {"id": "int_sum", "topic": "integral", "title": "Разложение на слагаемые", "source": "2012 · гл. 2, §1, §2 п. 1", "difficulty": "easy", "variants": 12}, {"id": "int_substitution", "topic": "integral", "title": "Подстановка", "source": "2012 · гл. 2, §2, п. 2", "difficulty": "medium", "variants": 12}, {"id": "int_parts", "topic": "integral", "title": "Интегрирование по частям", "source": "2012 · гл. 2, §2, п. 3", "difficulty": "hard", "variants": 12}, {"id": "int_rational", "topic": "integral", "title": "Рациональные дроби", "source": "2012 · гл. 2, §2, п. 4", "difficulty": "hard", "variants": 12}, {"id": "int_trig", "topic": "integral", "title": "Тригонометрические выражения", "source": "2012 · гл. 2, §2, п. 5", "difficulty": "medium", "variants": 12}, {"id": "int_root", "topic": "integral", "title": "Иррациональные выражения", "source": "2012 · гл. 2, §2, п. 6", "difficulty": "medium", "variants": 12}, {"id": "int_definite", "topic": "definite", "title": "Определённый интеграл", "source": "2012 · гл. 2, §3, п. 3", "difficulty": "medium", "variants": 12}, {"id": "part_first", "topic": "partial", "title": "Частные производные первого порядка", "source": "2011 · гл. 1, §2, п. 1", "difficulty": "easy", "variants": 12}, {"id": "part_chain", "topic": "partial", "title": "Частные производные сложной функции", "source": "2011 · гл. 1, §2, п. 1, 3", "difficulty": "medium", "variants": 12}, {"id": "part_second", "topic": "partial", "title": "Частные производные второго порядка", "source": "2011 · гл. 1, §2, п. 6", "difficulty": "hard", "variants": 12}, {"id": "part_mixed", "topic": "partial", "title": "Смешанные частные производные", "source": "2011 · гл. 1, §2, п. 6", "difficulty": "hard", "variants": 12}, {"id": "int_division", "topic": "integral", "title": "Неправильные рациональные дроби", "source": "2012 · гл. 2, §2, п. 4", "difficulty": "hard", "variants": 12}, {"id": "int_simple_fractions", "topic": "integral", "title": "Разложение на простые дроби", "source": "2012 · гл. 2, §2, п. 4", "difficulty": "hard", "variants": 12}, {"id": "int_repeated_factor", "topic": "integral", "title": "Дроби с кратным корнем", "source": "2012 · гл. 2, §2, п. 4", "difficulty": "hard", "variants": 12}, {"id": "int_complete_square", "topic": "integral", "title": "Квадратный трёхчлен: выделение квадрата", "source": "2012 · гл. 2, §2, п. 4", "difficulty": "medium", "variants": 12}, {"id": "int_trig_odd", "topic": "integral", "title": "Нечётные степени синуса и косинуса", "source": "2012 · гл. 2, §2, п. 5", "difficulty": "hard", "variants": 12}, {"id": "int_trig_product", "topic": "integral", "title": "Произведение тригонометрических функций", "source": "2012 · гл. 2, §2, п. 5", "difficulty": "medium", "variants": 12}, {"id": "int_root_trig", "topic": "integral", "title": "Иррациональности: тригонометрическая замена", "source": "2012 · гл. 2, §2, п. 6", "difficulty": "hard", "variants": 12}, {"id": "def_substitution", "topic": "definite", "title": "Определённый интеграл: замена переменной", "source": "2012 · гл. 2, §3, п. 4", "difficulty": "medium", "variants": 12}, {"id": "def_parts", "topic": "definite", "title": "Определённый интеграл: по частям", "source": "2012 · гл. 2, §3, п. 4", "difficulty": "hard", "variants": 12}, {"id": "def_between", "topic": "definite", "title": "Площадь между двумя кривыми", "source": "2012 · гл. 2, §3, п. 5", "difficulty": "medium", "variants": 12}, {"id": "def_volume", "topic": "definite", "title": "Объём тела вращения вокруг Ox", "source": "2012 · гл. 2, §3, п. 5", "difficulty": "hard", "variants": 12}, {"id": "def_improper_inf", "topic": "definite", "title": "Несобственный интеграл I рода", "source": "2012 · гл. 2, §4, п. 1", "difficulty": "hard", "variants": 12}, {"id": "def_improper_break", "topic": "definite", "title": "Несобственный интеграл II рода", "source": "2012 · гл. 2, §4, п. 2", "difficulty": "hard", "variants": 12}, {"id": "def_improper_inner", "topic": "definite", "title": "Несобственный интеграл: разрыв внутри", "source": "2012 · гл. 2, §4, п. 2", "difficulty": "hard", "variants": 12}];
  const el = document.createElement.bind(document);
  let toastTimeout;

  function toast(msg) {
    $('toast').textContent = msg;
    $('toast').classList.remove('hidden');
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => $('toast').classList.add('hidden'), 5200);
  }

  async function api(path, data = {}) {
    const response = await fetch('/api/' + path, {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({...data, init_data: initData})
    });
    let result;
    try { result = await response.json(); } catch (_) { throw new Error('Сервер вернул непонятный ответ.'); }
    if (!response.ok) {
      const msg = typeof result.detail === 'string' ? result.detail : 'Не удалось выполнить запрос.';
      throw new Error(msg);
    }
    return result;
  }

  function show(screen) {
    if (screen === 'task' && !state.task) screen = 'home';
    document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === 'screen-' + screen));
    document.querySelectorAll('.bottom-nav button').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.screen === screen || (screen === 'difficulty' && btn.dataset.screen === 'home'));
    });
    window.scrollTo(0, 0);
    if (screen === 'profile') loadProfile();
    if (screen === 'top') loadTop();
    if (screen === 'theory') renderLessons();
    if (screen === 'rhtu') renderCourse();
    if (screen === 'home') loadDailyStatus();
  }

  let typesetting = Promise.resolve();
  function typeset(node) {
    typesetting = typesetting.catch(()=>{}).then(async()=>{
      if (!node.isConnected) return;
      await window.MathJax?.startup?.promise;
      if (!window.MathJax?.typesetPromise || !node.isConnected) return;
      window.MathJax.typesetClear?.([node]);
      await window.MathJax.typesetPromise([node]);
    }).catch(err => console.warn('MathJax:', err));
  }

  function putLatex(id, latex) {
    const target = $(id);
    target.textContent = '\\[' + latex + '\\]';
    typeset(target);
  }

  function updateProfile(p) {
    state.profile = p;
    $('level-pill').textContent = '★ Ур. ' + p.level;
    $('home-xp').textContent = p.xp + ' XP';
    $('home-progress').style.width = p.progress + '%';
    $('home-streak').textContent = '🔥 ' + p.streak;
    $('profile-name').textContent = p.nickname;
    $('profile-level').textContent = 'Уровень ' + p.level;
    $('profile-xp').textContent = p.xp + ' XP';
    $('profile-solved').textContent = p.solved;
    $('profile-mistakes').textContent = p.mistakes;
    $('profile-best').textContent = p.best_streak;
    renderAchievements(p.achievements || []);
  }

  async function loadProfile() {
    try { updateProfile(await api('profile')); }
    catch (e) { toast(e.message); }
  }

  async function loadTop() {
    try {
      const leaders = (await api('leaderboard')).leaders;
      const target = $('leaders');
      target.replaceChildren();
      if (!leaders.length) {
        target.textContent = 'Рейтинг пока пуст. Реши первую задачу!'; return;
      }
      leaders.forEach((p, i) => {
        const row = el('div'); row.className = 'leader-row';
        const rank = el('span'); rank.className = 'leader-rank'; rank.textContent = String(i + 1);
        const name = el('span'); name.className = 'leader-name'; name.textContent = p.nickname;
        const xp = el('span'); xp.className = 'leader-points'; xp.textContent = p.xp + ' XP';
        row.append(rank, name, xp); target.appendChild(row);
      });
    } catch (e) { toast(e.message); }
  }

  function feedback(msg, kind) {
    const node = $('feedback'); node.className = 'feedback ' + kind; node.textContent = msg;
  }

  function prepareTask(task) {
    state.task = task;
    state.course = task.course || null;
    state.topic = task.topic;
    state.difficulty = task.difficulty;
    state.solutionReady = false;
    state.solution = null;
    $('task-topic').textContent = TOPIC_NAMES[task.topic].toUpperCase();
    $('task-xp').textContent = '+' + (task.possible_xp + (task.daily ? 25 : 0)) + ' XP';
    $('daily-indicator').classList.toggle('hidden', !task.daily);
    $('rhtu-task-label').classList.toggle('hidden', !state.course);
    $('rhtu-task-label').textContent = state.course ? `РХТУ · ${state.course.title} · вариант ${state.course.variant}/${state.course.total} · ${state.course.source}` : '';
    $('task-input-note').textContent = task.topic === 'partial' ? 'Введи выражение для указанной частной производной. Используй переменные из условия (m, p или x, y).'
      : task.topic === 'limit' ? 'Ответом может быть число, дробь или ∞. Например: 3/2, e^2, −∞.'
      : 'Записывай степени через ^, экспоненту как e^x. Для первообразной +C необязательно.';
    $('answer-input').placeholder = task.topic === 'partial' ? 'Например: 2mp + p²' : task.topic === 'limit' ? 'Например: 3/2 или ∞' : 'Например: 4e^x или x²/2';
    if (task.graph?.kind === 'improper') {
      $('task-input-note').textContent = 'Исследуй сходимость. Если интеграл сходится, введи его значение; если расходится к +∞, введи ∞.';
      $('answer-input').placeholder = 'Например: 3/2 или ∞';
    }
    window.MathQuestMathInput?.setTopic(task.graph?.kind === 'improper' ? 'limit' : task.topic);
    putLatex('task-formula', task.question_latex);
    $('answer-input').value = '';
    window.MathQuestMathInput?.refresh();
    $('answer-input').disabled = false;
    $('check-btn').disabled = false;
    $('hint-btn').disabled = false;
    $('skip-btn').disabled = false;
    $('answer-area').classList.remove('hidden');
    $('feedback').className = 'feedback hidden';
    $('solution').classList.add('hidden');
    $('plot').replaceChildren();
    $('chart-controls').replaceChildren();
    show('task');
  }

  let loadingTask = false;
  async function newTask() {
    if (loadingTask) return;
    loadingTask = true;
    const course = state.course;
    const btn = document.querySelector('.difficulty-list button[data-difficulty="' + state.difficulty + '"]');
    if (btn) btn.disabled = true;
    try {
      prepareTask(await api('task', {topic: state.topic, difficulty: state.difficulty, ...(course ? {course_section: course.section, variant: course.variant} : {})}));
      return true;
    } catch (e) { toast(e.message); return false; }
    finally { loadingTask = false; if (btn) btn.disabled = false; }
  }

  async function loadDailyStatus() {
    try {
      const daily = await api('daily');
      state.dailyDate = daily.date;
      $('daily-status').textContent = daily.task.completed
        ? (daily.task.correct ? '✅ Сегодня уже решено! Завтра будет новое.' : 'Сегодня пропущено. Завтра новое задание.')
        : 'Новая задача дня · +25 XP за верный ответ';
    } catch (e) { $('daily-status').textContent = 'Открыть ежедневное задание'; }
  }

  async function openDaily() {
    $('daily-open').disabled = true;
    try {
      const data = await api('daily');
      prepareTask(data.task);
      if (data.task.completed) {
        feedback(data.task.correct ? '✅ Задание дня уже выполнено!' : 'Это задание сегодня было пропущено.', 'info');
        finishTask(data.task);
      }
    } catch (e) { toast(e.message); }
    finally { $('daily-open').disabled = false; }
  }

  function renderAchievements(items) {
    const parent = $('achievements'); parent.replaceChildren();
    $('badges-counter').textContent = items.filter(x => x.unlocked).length + ' / ' + items.length + ' открыто';
    items.forEach(a => {
      const box = el('div'); box.className = 'achievement' + (a.unlocked ? '' : ' locked');
      const emoji = el('span'); emoji.textContent = a.emoji;
      const title = el('strong'); title.textContent = a.title;
      const desc = el('small'); desc.textContent = a.description;
      const bar = el('div'); bar.className = 'badge-bar';
      const fill = el('div'); fill.className = 'badge-fill'; fill.style.width = (100 * a.progress / a.goal) + '%';
      const count = el('div'); count.className = 'badge-count';
      count.textContent = a.unlocked ? '✓ Открыто' : a.progress + ' / ' + a.goal;
      bar.append(fill); box.append(emoji, title, desc, bar, count); parent.append(box);
    });
  }

  const theoryLessons = window.MATH_QUEST_LESSONS || [];
  let openLesson = null;
  let theorySearch = '';
  let theoryScroll = 0;
  function theoryText(tag, text, cls) {
    const n=el(tag); n.textContent=text; if(cls)n.className=cls; return n;
  }
  function theoryMath(tex) {
    const n=el('div'); n.className='theory-equation'; n.textContent='\\['+tex+'\\]'; return n;
  }
  function theoryButton(label,cls,click) {
    const b=theoryText('button',label,cls); b.type='button'; b.addEventListener('click',click); return b;
  }
  function theoryBack() { openLesson=null; renderLessons(); requestAnimationFrame(()=>window.scrollTo({top:theoryScroll,behavior:'instant'})); }
  function showLesson(lesson) { theoryScroll=window.scrollY; openLesson=lesson.id; renderLessons(); window.scrollTo({top:0,behavior:'instant'}); }
  function theoryBlock(title,blocks,numbered=false) {
    const section=el('section'); section.className='theory-block'; section.append(theoryText('h3',title));
    blocks.forEach((block,i)=>{
      const part=el('div'); part.className='theory-part';
      if(numbered)part.append(theoryText('span','Шаг '+(i+1),'theory-step-label'));
      part.append(theoryText('p',block.text)); if(block.math)part.append(theoryMath(block.math)); section.append(part);
    }); return section;
  }
  function renderTheoryTable(lesson) {
    const section=el('section');section.className='theory-block';section.append(theoryText('h3','Справочная таблица'));
    const names=lesson.topic==='derivative'?['Функция','Производная']:lesson.topic==='integral'?['Подынтегральная функция','Первообразная']:['Выражение','Эквивалент при t → 0'];
    const table=el('table'); table.className='theory-table';const head=el('thead'),tr=el('tr');
    names.forEach(name=>{const th=theoryText('th',name);th.scope='col';tr.append(th);});head.append(tr);table.append(head);
    const body=el('tbody');
    lesson.table.forEach(([a,b,note])=>{
      const tr=el('tr'); [a,b].forEach(tex=>{const td=el('td');td.append(theoryMath(tex));tr.append(td);});body.append(tr);
      if(note){const row=el('tr');row.className='theory-table-note';const td=theoryText('td',note);td.colSpan=2;row.append(td);body.append(row);}
    });table.append(body);const wrap=el('div');wrap.className='theory-table-wrap';wrap.append(table);section.append(wrap);return section;
  }
  function renderLessonDetail(lesson) {
    const target=$('lesson-list'); target.replaceChildren();
    const article=el('article');article.className='theory-detail';
    article.append(theoryButton('← К оглавлению','back-link',theoryBack));
    const head=el('header');head.className='theory-detail-head';
    head.append(theoryText('div',TOPIC_NAMES[lesson.topic].toUpperCase(),'section-kicker'),theoryText('h2',lesson.title),theoryText('p',lesson.intro)); article.append(head);
    article.append(theoryBlock('Определения и формулы',lesson.rules));
    if(lesson.table.length)article.append(renderTheoryTable(lesson));
    article.append(theoryBlock('Пример с решением',lesson.steps,true));
    const warn=el('aside');warn.className='theory-warning';warn.append(theoryText('strong','На что обратить внимание'),theoryText('p',lesson.warning));article.append(warn);
    const source=el('div');source.className='theory-source';source.append(theoryText('strong','Основа урока'),theoryText('p',lesson.source+'. Объяснения и примеры — авторские.'));article.append(source);
    const practice=el('section');practice.className='theory-block theory-practice';practice.append(theoryText('h3','Закрепить на практике'));
    const sections=lesson.practice.map(id=>COURSE_SECTIONS.find(s=>s.id===id)).filter(Boolean);
    sections.forEach(section=>practice.append(theoryButton(section.title+' · '+section.variants+' вариантов →','theory-practice-btn',()=>{state.rhtuReturn='theory';state.rhtuFilter=section.topic;chooseMethod(section);}))); 
    if(!sections.length)practice.append(theoryText('p','Это дополнительный материал. Отдельных заданий на эту тему пока нет.','muted'));
    const related=theoryLessons.filter(x=>x.topic===lesson.topic); const idx=related.findIndex(x=>x.id===lesson.id);
    if(related[idx+1])practice.append(theoryButton('Следующий урок →','theory-next',()=>showLesson(related[idx+1])));
    article.append(practice);target.append(article);typeset(article);
  }
  function renderTheoryList() {
    const list=$('lesson-list');list.replaceChildren();
    const query=theorySearch.trim().toLocaleLowerCase('ru').replace(/ё/g,'е');
    const matches=theoryLessons.filter(item=>{
      const hay=[item.title,item.intro,item.tags,item.source,TOPIC_NAMES[item.topic],...item.rules.map(r=>r.text),...item.table.flat()].join(' ').toLocaleLowerCase('ru').replace(/ё/g,'е');
      return (state.lessonFilter==='all'||item.topic===state.lessonFilter)&&query.split(/\s+/).every(q=>hay.includes(q));
    });
    $('theory-count').textContent=`Найдено: ${matches.length} из ${theoryLessons.length} уроков`;
    if(!matches.length){list.append(theoryText('p','Ничего не найдено. Попробуй другое слово или выбери «Все темы».','muted'));return;}
    const order=['limit','derivative','integral','definite','partial'];
    order.forEach(topic=>{
      const group=matches.filter(x=>x.topic===topic);if(!group.length)return;
      const section=el('section');section.className='theory-chapter';section.append(theoryText('h3',TOPIC_NAMES[topic]+' · '+group.length));
      group.forEach(lesson=>{
        const btn=el('button');btn.type='button';btn.className='theory-lesson-link';
        const body=el('span');body.append(theoryText('strong',lesson.title),theoryText('small',lesson.table.length?'Справочник · '+lesson.table.length+' формул':'Теория · пример с решением'));
        btn.append(body,theoryText('span','→','theory-arrow-small'));btn.addEventListener('click',()=>showLesson(lesson));section.append(btn);
      });list.append(section);
    });
  }
  function renderLessons() {
    const detail=theoryLessons.find(x=>x.id===openLesson);
    $('theory-overview').classList.toggle('hidden',Boolean(detail));
    if(detail){renderLessonDetail(detail);return;}
    const filters=$('lesson-filters');filters.replaceChildren();
    const options=[['all','Все темы'],...Object.entries(TOPIC_NAMES)];
    options.forEach(([key,name])=>{
      const btn=theoryButton(name,state.lessonFilter===key?'active':'',()=>{state.lessonFilter=key;renderLessons();});
      btn.setAttribute('aria-pressed',String(state.lessonFilter===key));filters.append(btn);
    });
    $('theory-search').value=theorySearch;
    const refs=$('theory-quick');refs.replaceChildren();
    ['derivative','integral','limit'].map(topic=>theoryLessons.find(x=>x.topic===topic&&x.table.length)).filter(Boolean).forEach(lesson=>refs.append(theoryButton(lesson.topic==='derivative'?'Таблица производных':lesson.topic==='integral'?'Таблица интегралов':'Эквивалентные бесконечно малые','theory-quick-btn',()=>showLesson(lesson))));
    renderTheoryList();
  }
  $('theory-search').addEventListener('input',e=>{theorySearch=e.target.value;renderTheoryList();});

  async function hint() {
    if (!state.task || state.solutionReady) return;
    try {
      const data = await api('hint', {task_id: state.task.task_id});
      feedback('💡 ' + data.hint + '\nЗа ответ теперь можно получить ' + data.possible_xp + ' XP.', 'info');
      $('hint-btn').disabled = true;
    } catch (e) { toast(e.message); }
  }

  async function submit() {
    if (!state.task || state.solutionReady) return;
    const answer = $('answer-input').value.trim();
    if (!answer) return toast('Сначала напиши ответ.');
    $('check-btn').disabled = true;
    try {
      const data = await api('check', {task_id: state.task.task_id, answer});
      if (data.correct) {
        updateProfile(data.profile);
        feedback('✅ Верно! +' + data.xp_gained + ' XP. Посмотри объяснение и график ниже.', 'correct');
        finishTask(data);
      } else {
        feedback('🟠 ' + data.message, 'wrong');
        await loadProfile();
      }
    } catch (e) { toast(e.message); }
    finally { if (!state.solutionReady) $('check-btn').disabled = false; }
  }

  async function skip() {
    if (!state.task || state.solutionReady) return;
    $('skip-btn').disabled = true;
    try {
      const data = await api('skip', {task_id: state.task.task_id});
      updateProfile(data.profile);
      feedback('Решение пропущено. Посмотри разбор и график — он поможет в следующий раз.', 'info');
      finishTask(data);
    } catch (e) { toast(e.message); $('skip-btn').disabled = false; }
  }

  function finishTask(data) {
    state.solutionReady = true;
    state.solution = data;
    state.visibleSteps = 0;
    $('answer-area').classList.add('hidden');
    $('solution').classList.remove('hidden');
    putLatex('final-answer', (state.task.topic === 'integral' ? 'F(x)=' : '\\text{Ответ: }') + data.answer_latex);
    $('explanation').textContent = data.explanation;
    $('solution-steps').replaceChildren();
    $('steps-count').textContent = 'Шаг 0 из ' + (data.steps || []).length;
    $('reveal-step').classList.remove('hidden');
    $('reveal-step').textContent = 'Показать следующий шаг →';
    $('graph-intro-text').textContent = ({
      derivative:'Наклон касательной в точке равен значению производной. Перемещай точку по кривой.',
      integral:'Все первообразные отличаются только константой C. Измени C и сравни графики.',
      definite:'Изменяй верхнюю границу t: закрашенная область и интеграл от a до t будут меняться.',
      limit:'Наблюдай, как ведёт себя график при приближении аргумента к предельной точке или к бесконечности.',
      partial:'Зафиксируй одну переменную. Частная производная — наклон касательной к сечению графика по другой переменной.'
    })[state.task.topic];
    if (state.task.graph?.curve_label === 'y′(x)') $('graph-intro-text').textContent = 'Для второй производной строим график первой производной: наклон касательной равен y″.';
    if (state.task.graph?.kind === 'between') $('graph-intro-text').textContent = 'Двигай верхнюю границу и наблюдай площадь между двумя кривыми.';
    if (state.task.graph?.kind === 'volume') $('graph-intro-text').textContent = 'Верхняя и нижняя линии показывают радиус тела при вращении вокруг Ox; накопленный объём вычисляется по площадям круглых сечений.';
    if (state.task.graph?.kind === 'improper') $('graph-intro-text').textContent = 'Двигай конечную границу к особой точке или дальше к бесконечности. График показывает приближение интеграла; сходимость определяется строгим вычислением предела.';
    $('next-btn').firstChild.textContent = state.course ? 'Следующий вариант ' : 'Следующая задача ';
    switchSolutionTab('steps');
    revealStep();
    if (state.task.daily) loadDailyStatus();
    setTimeout(() => $('solution').scrollIntoView({behavior:'smooth',block:'start'}), 180);
  }

  function revealStep() {
    if (!state.solution) return;
    const steps = state.solution.steps || [];
    if (state.visibleSteps >= steps.length) return;
    const step = steps[state.visibleSteps];
    const article = el('article'); article.className = 'solve-step';
    const head = el('div'); head.className = 'solve-step-head';
    const index = el('span'); index.className = 'solve-step-number';index.textContent = String(state.visibleSteps + 1);
    const title = el('span'); title.textContent = step.title; head.append(index,title);
    const formula = el('div'); formula.className = 'solve-step-formula';
    formula.textContent = '\\[' + step.latex + '\\]';
    const note = el('p'); note.className = 'solve-step-note';note.textContent = step.note;
    article.append(head,formula,note);$('solution-steps').append(article);
    state.visibleSteps += 1;
    $('steps-count').textContent = 'Шаг ' + state.visibleSteps + ' из ' + steps.length;
    if (state.visibleSteps >= steps.length) {
      $('reveal-step').textContent = 'Все шаги открыты ✓ Перейди на график ↑';
      $('reveal-step').classList.add('hidden');
    }
    typeset(formula);
  }

  function switchSolutionTab(tab) {
    state.solutionTab = tab;
    $('steps-pane').classList.toggle('hidden',tab !== 'steps');
    $('graph-pane').classList.toggle('hidden',tab !== 'graph');
    document.querySelectorAll('[data-solution-tab]').forEach(btn => {
      const active = btn.dataset.solutionTab === tab;
      btn.classList.toggle('active',active);
      btn.setAttribute('aria-selected',String(active));
    });
    if (tab === 'graph' && state.task?.graph) {
      drawGraph(state.task.graph);
      requestAnimationFrame(() => window.Plotly?.Plots?.resize($('plot')));
    }
  }

  function number(v) { return typeof v === 'number' && Number.isFinite(v) ? v : null; }
  function round(v) { return Number.isFinite(v) ? Math.round(v * 1000) / 1000 : '?'; }
  const colors = {blue: '#2385E5', cyan: '#06B6D4', orange: '#F3A34A', purple: '#A979E0'};
  const layoutBase = {
    autosize: true, height: 340, margin: {l: 43, r: 12, t: 21, b: 38},
    paper_bgcolor: '#FFFFFF', plot_bgcolor: '#FFFFFF',
    font: {color: '#34465E', size: 11},
    xaxis: {title: 'x', zeroline: true, zerolinecolor: '#8296B0', gridcolor: '#e6ecf2'},
    yaxis: {title: 'y', zeroline: true, zerolinecolor: '#8296B0', gridcolor: '#e6ecf2'},
    showlegend: true, legend: {orientation: 'h', y: -0.3, x: 0},
    hovermode: 'x', dragmode: 'pan'
  };
  function curve(x, y, name, color = colors.blue, dash = 'solid') {
    return {x, y, name, type: 'scatter', mode: 'lines', connectgaps: false,
      line: {color, width: 3, dash}};
  }
  function plot(traces, xLabel = 'x', yLabel = 'y') {
    if (!window.Plotly) { $('plot-caption').textContent = 'Не загрузилась библиотека графиков. Обнови приложение.'; return; }
    // Новый Plotly срывает регистрацию кнопок только внутри своего div — остальной UI не затрагивается.
    const layout = JSON.parse(JSON.stringify(layoutBase));
    layout.xaxis.title = xLabel; layout.yaxis.title = yLabel;
    window.Plotly.react($('plot'), traces, layout,
      {responsive: true, displayModeBar: false, scrollZoom: false});
  }

  function control(label, min, max, value, step, update) {
    const target = $('chart-controls'); target.replaceChildren();
    const caption = el('label'); caption.textContent = label;
    const slider = el('input'); slider.type = 'range'; slider.min = min; slider.max = max;
    slider.step = step; slider.value = value;
    slider.addEventListener('input', () => update(Number(slider.value)));
    target.append(caption, slider);
    update(Number(value));
  }

  function interp(x, y, target) {
    for (let i = 1; i < x.length; i++) {
      if (x[i] >= target && x[i - 1] <= target) {
        if (number(y[i]) === null || number(y[i-1]) === null) return null;
        const frac = (target - x[i - 1]) / (x[i] - x[i - 1]);
        return y[i - 1] + (y[i] - y[i - 1]) * frac;
      }
    }
    return null;
  }

  function drawGraph(g) {
    $('chart-controls').replaceChildren();
    const x = g.x, y = g.y;
    if (g.kind === 'between') {
      control('Перемещай верхнюю границу t',0,g.area_x.length-1,g.area_x.length-1,1,idx=>{
        const xx=g.area_x.slice(0,idx+1), yy=g.upper.slice(0,idx+1), lower=g.lower.slice(0,idx+1);
        plot([curve(g.area_x,g.lower,'Нижняя кривая',colors.purple),curve(g.area_x,g.upper,'Верхняя кривая'),
          {x:xx.concat([...xx].reverse()),y:yy.concat([...lower].reverse()),type:'scatter',mode:'lines',fill:'toself',name:'Площадь',line:{width:0},fillcolor:'rgba(6,182,212,.3)'}]);
        $('plot-caption').textContent='t = '+round(g.area_x[idx])+' · площадь между кривыми ≈ '+round(g.accumulated[idx]);
      });
    } else if (g.kind === 'volume') {
      control('Перемещай сечение t',0,g.area_x.length-1,g.area_x.length-1,1,idx=>{
        const rr=g.radius, xx=g.area_x, r=rr[idx], xxpart=xx.slice(0,idx+1), rrpart=rr.slice(0,idx+1);
        plot([curve(xx,rr,'R(x)'),curve(xx,rr.map(v=>-v),'−R(x)',colors.blue),
          {x:xxpart.concat([...xxpart].reverse()),y:rrpart.concat([...rrpart].reverse().map(v=>-v)),type:'scatter',mode:'lines',fill:'toself',name:'Осевое сечение',line:{width:0},fillcolor:'rgba(6,182,212,.25)'},
          {x:[xx[idx],xx[idx]],y:[-r,r],type:'scatter',mode:'lines',name:'Диаметр сечения',line:{color:colors.orange,width:3}}]);
        $('plot-caption').textContent='t = '+round(xx[idx])+' · радиус ≈ '+round(r)+' · объём от 0 до t ≈ '+round(g.accumulated[idx])+'. Закрашено осевое сечение, не объём.';
      });
    } else if (g.kind === 'improper') {
      const inf=g.mode==='infinite', mid=g.mode==='interior';
      control(inf?'Увеличивай конечную границу T':mid?'Уменьшай ε и δ (одновременно для рисунка)':'Приближай ε к нулю',0,g.cutoffs.length-1,25,1,idx=>{
        const t=g.cutoffs[idx];
        let left=[], right=[];
        for(let i=0;i<x.length;i++) if(inf?x[i]<=t:mid?Math.abs(x[i])>=t:x[i]>=t){if(mid&&x[i]<0)left.push([x[i],y[i]]);else right.push([x[i],y[i]]);}
        const shaded=(pairs,name)=>({x:pairs.map(p=>p[0]),y:pairs.map(p=>p[1]),type:'scatter',mode:'lines',fill:'tozeroy',name,line:{color:colors.cyan,width:1},fillcolor:'rgba(6,182,212,.28)'});
        plot([curve(x,y,'f(x)'),...(mid?[shaded(left,'Левая часть')]:[]),shaded(right,mid?'Правая часть':'Конечная область')]);
        $('plot-caption').textContent=(inf?'T = ':mid?'ε = δ = ':'ε = ')+round(t)+' · усечённый интеграл ≈ '+round(g.accumulated[idx])+ (mid?'. В решении пределы проверяются независимо.':'. Это конечное приближение, не доказательство сходимости.');
      });
    } else if (g.kind === 'area') {
      const limit = g.area_x.length - 1;
      control('Перемещай верхнюю границу интеграла t', 0, limit, limit, 1, idx => {
        const xs = g.area_x.slice(0, idx + 1);
        const ys = g.area_y.slice(0, idx + 1);
        const positive = ys.map(v => v === null ? null : Math.max(v, 0));
        const negative = ys.map(v => v === null ? null : Math.min(v, 0));
        const end = g.area_x[idx];
        const accumulated = g.accumulated?.[idx];
        plot([
          {x: xs,y:positive,type:'scatter',mode:'lines',fill:'tozeroy',name:'Выше OX (+)',
           line:{color:'#13AEBE',width:1},fillcolor:'rgba(6,182,212,0.30)'},
          {x: xs,y:negative,type:'scatter',mode:'lines',fill:'tozeroy',name:'Ниже OX (−)',
           line:{color:'#D8902E',width:1},fillcolor:'rgba(243,163,74,0.33)'},
          curve(x,y,'f(x)'),
          {x:[end,end],y:[0,interp(g.area_x,g.area_y,end)],type:'scatter',mode:'lines',
           name:'Верхняя граница t',line:{color:'#A979E0',width:2,dash:'dot'}}
        ]);
        $('plot-caption').textContent = 't = ' + round(end) + ' · ∫ от ' + g.a + ' до t ≈ ' + round(accumulated)
          + '. Зелёная часть добавляет площадь, оранжевая вычитает.';
      });
    } else if (g.kind === 'family') {
      control('Изменяй C и наблюдай, как первообразная сдвигается по вертикали', -3, 3, 0, 0.5, C => {
        const shifted = g.primitive.map(v => v === null ? null : v + C);
        plot([curve(x, y, 'f(x)', '#a1acba', 'dot'), curve(x, shifted, 'F(x) + C', colors.purple)]);
        $('plot-caption').textContent = 'Сейчас C = ' + C + '. Производная F(x) + C одинакова для любого C.';
      });
    } else if (g.kind === 'tangent') {
      control('Перемести точку касания', 0, x.length - 1, Math.floor(x.length / 2), 1, idx => {
        const x0 = x[idx], y0 = y[idx], slope = g.dy[idx];
        if (number(y0) === null || number(slope) === null) return;
        const tx = [x0 - 1, x0 + 1], ty = tx.map(v => y0 + slope * (v - x0));
        plot([curve(x, y, g.curve_label || 'f(x)'), curve(tx, ty, 'Касательная', colors.orange),
          {x: [x0], y: [y0], mode: 'markers', type: 'scatter', name: 'Точка касания', marker: {size: 9, color: '#DF831B'}}]);
        $('plot-caption').textContent = 'x = ' + round(x0) + ' · Наклон касательной ' + (g.slope_label || 'f′(x)') + ' = ' + round(slope) + '.';
      });
    } else if (g.kind === 'partial') {
      const controls = $('chart-controls');
      function addSlider(label, max, value) {
        const caption = el('label'); caption.textContent = label;
        const range = el('input'); range.type='range'; range.min=0; range.max=max; range.step=1; range.value=value;
        controls.append(caption,range); return range;
      }
      const fixed = addSlider('Фиксируем ' + g.fixed_var, g.fixed.length-1, Math.floor(g.fixed.length/2));
      const moving = addSlider('Перемещаем ' + g.var, x.length-1, Math.floor(x.length/2));
      function refreshSlice() {
        const fi = Number(fixed.value), i = Number(moving.value), yy = g.slices[fi], slopes = g.slopes[fi];
        const x0=x[i], y0=yy[i], slope=slopes[i];
        const traces=[curve(x, yy, g.curve_label+' · сечение')];
        if (number(y0)!==null && number(slope)!==null) {
          const tx=[x0-.65,x0+.65];
          traces.push(curve(tx, tx.map(v=>y0+slope*(v-x0)), 'Касательная', colors.orange), {x:[x0],y:[y0],type:'scatter',mode:'markers',name:'Точка касания',marker:{size:9,color:colors.orange}});
        }
        plot(traces,g.var,g.curve_label);
        $('plot-caption').textContent = g.fixed_var+' = '+round(g.fixed[fi])+' (фиксировано) · '+g.var+' = '+round(x0)+' · наклон = '+(number(slope)===null?'вне диапазона графика':round(slope));
      }
      fixed.addEventListener('input',refreshSlice); moving.addEventListener('input',refreshSlice); refreshSlice();
    } else if (g.kind === 'limit') {
      if (g.at === 'inf') {
        control('Перемещай точку вправо, к бесконечности', 0, x.length - 1, 30, 1, idx => {
          const value = y[idx];
          plot([curve(x, y, 'f(x)'), ...(Number.isFinite(g.limit) ? [curve([x[0],x[x.length-1]],[g.limit,g.limit],'Предел',colors.cyan,'dash')] : []), {x: [x[idx]], y: [value], type: 'scatter', mode: 'markers',
            name: 'x → ∞', marker: {color: colors.orange, size: 10}}]);
          $('plot-caption').textContent = 'При x = ' + round(x[idx]) + ' функция приближается к своему пределу.' + (Number.isFinite(g.limit) ? ' Значение предела ≈ '+round(g.limit)+'.' : '');
        });
      } else {
        control('Подвинь точки к пределу слева и справа', 0, 95, 55, 1, value => {
          const distance = g.approach?.[value] ?? (0.02 + 2.6 * (1 - value / 100) ** 2);
          const left = g.at - distance, right = g.at + distance;
          const ly = g.left_values ? g.left_values[value] : interp(x, y, left), ry = g.right_values ? g.right_values[value] : interp(x, y, right);
          const markerX = [], markerY = [];
          if (ly !== null) { markerX.push(left); markerY.push(ly); }
          if (ry !== null) { markerX.push(right); markerY.push(ry); }
          plot([curve(x, y, 'f(x)'),
            ...(Number.isFinite(g.limit) ? [curve([x[0],x[x.length-1]],[g.limit,g.limit],'Предельное значение',colors.cyan,'dash')] : []),
            ...(g.infinite_sign ? [curve([g.at,g.at],[0,g.infinite_sign*500],'Вертикальная асимптота',colors.purple,'dot')] : []),
            ...(Number.isFinite(g.limit) && !g.defined_at ? [{x:[g.at],y:[g.limit],type:'scatter',mode:'markers',name:'Выколотая точка',marker:{size:11,color:'#fff',line:{width:2,color:colors.purple}}}] : []),
            {x: markerX, y: markerY, type: 'scatter', mode: 'markers', name: 'С двух сторон',
             marker: {size: 10, color: colors.orange}}]);
          $('plot-caption').textContent = 'x → ' + round(g.at) + ' слева и справа · расстояние ' + round(distance) + (g.infinite_sign ? '. Значения неограниченно растут к '+(g.infinite_sign>0?'+∞':'−∞')+'. Часть вне масштаба графика скрыта.' : '. Высота стремится к ' + round(g.limit) + (g.defined_at ? '.' : '. Пустая точка означает: значение функции в самой точке не задано.'));
        });
      }
    }
  }

  // Обратная связь: не отправляем повторно, пока запрос выполняется.
  let reviewReturn = 'home';
  let sendingReview = false;
  const reviewForm = $('review-form');
  function updateReviewStars() {
    const score = Number(reviewForm.elements.rating.value || 0);
    reviewForm.querySelectorAll('.review-stars label').forEach((label, i) => {
      label.classList.toggle('filled', i < score);
    });
  }
  function reviewStatus(text, kind) {
    const node = $('review-status');
    node.textContent = text;
    node.className = 'feedback ' + kind;
  }
  document.querySelectorAll('[data-open-review]').forEach(button => button.addEventListener('click', () => {
    reviewReturn = button.closest('.screen').id === 'screen-profile' ? 'profile' : 'home';
    show('review');
  }));
  $('review-back').addEventListener('click', () => show(reviewReturn));
  reviewForm.addEventListener('change', updateReviewStars);
  $('review-message').addEventListener('input', () => {
    $('review-counter').textContent = $('review-message').value.length + ' / 2000';
  });
  reviewForm.addEventListener('submit', async event => {
    event.preventDefault();
    if (sendingReview) return;
    const message = $('review-message').value.trim();
    const rating = Number(reviewForm.elements.rating.value);
    if (rating < 1 || rating > 5 || message.length < 5) {
      reviewStatus('Поставь оценку и напиши хотя бы 5 символов.', 'wrong');
      return;
    }
    sendingReview = true;
    const send = $('review-send');
    const fields = Array.from(reviewForm.querySelectorAll('input, select, textarea, button'));
    fields.forEach(field => field.disabled = true);
    send.textContent = 'Отправляем…';
    reviewStatus('Отправляем отзыв…', 'info');
    try {
      const result = await api('feedback', {rating, category: $('review-category').value, message});
      if (result.ok !== true) throw new Error('Сервис не подтвердил отправку.');
      reviewForm.reset();
      updateReviewStars();
      $('review-counter').textContent = '0 / 2000';
      reviewStatus('✓ Спасибо! Сервис принял отзыв для отправки команде.', 'correct');
    } catch (error) {
      reviewStatus(error.message || 'Не удалось отправить отзыв. Попробуй позже.', 'wrong');
    } finally {
      fields.forEach(field => field.disabled = false);
      sendingReview = false;
      send.textContent = 'Отправить отзыв →';
    }
  });

  function renderCourse() {
    const filters=$('rhtu-filters'), list=$('rhtu-sections'); filters.replaceChildren(); list.replaceChildren();
    for (const topic of ['limit','derivative','integral','definite','partial']) {
      const b=el('button'); b.type='button'; b.textContent=TOPIC_NAMES[topic]; b.classList.toggle('active',state.rhtuFilter===topic);
      b.addEventListener('click',()=>{state.rhtuFilter=topic;renderCourse();}); filters.append(b);
    }
    for (const section of COURSE_SECTIONS.filter(s=>s.topic===state.rhtuFilter)) {
      const b=el('button'); b.type='button'; b.className='rhtu-method';
      const body=el('span'), title=el('strong'), source=el('small'), arrow=el('b');
      title.textContent=section.title; source.textContent=section.source+' · '+section.variants+' вариантов'; arrow.textContent='→';
      body.append(title,source); b.append(body,arrow); list.append(b);
      b.addEventListener('click',()=>chooseMethod(section));
    }
  }
  function chooseMethod(section) {
    state.selectedSection=section;
    $('rhtu-method-title').textContent=section.title;
    $('rhtu-method-source').textContent=section.source+' · '+({easy:'10',medium:'20',hard:'30'})[section.difficulty]+' XP за ответ';
    const select=$('rhtu-variant-number'); select.replaceChildren();
    for(let i=1;i<=section.variants;i++){const opt=el('option');opt.value=String(i);opt.textContent='Вариант '+i;select.append(opt);}
    show('rhtu-variant');
  }
  $('rhtu-open').addEventListener('click',()=>{state.rhtuReturn='home';state.rhtuFilter='limit';show('rhtu');});
  $('rhtu-by-topic').addEventListener('click',()=>{state.rhtuReturn='difficulty';state.rhtuFilter=state.topic;show('rhtu');});
  $('rhtu-back').addEventListener('click',()=>show(state.rhtuReturn));
  $('rhtu-variant-back').addEventListener('click',()=>show(state.rhtuReturn==='theory'?'theory':'rhtu'));
  $('rhtu-start').addEventListener('click',async()=>{
    if (loadingTask || !state.selectedSection) return;
    const s=state.selectedSection;
    state.topic=s.topic;state.difficulty=s.difficulty;
    state.course={section:s.id,variant:Number($('rhtu-variant-number').value),total:s.variants};
    $('rhtu-start').disabled=true;
    try{if(await newTask()) state.rhtuReturn='home';}finally{$('rhtu-start').disabled=false;}
  });
  document.querySelectorAll('.topic').forEach(btn => btn.addEventListener('click', () => {
    state.course = null;
    state.topic = btn.dataset.topic;
    $('difficulty-topic').textContent = TOPIC_NAMES[state.topic];
    show('difficulty');
  }));
  document.querySelectorAll('[data-difficulty]').forEach(btn => btn.addEventListener('click', () => {
    state.course = null; state.difficulty = btn.dataset.difficulty; newTask();
  }));
  document.querySelectorAll('.bottom-nav button').forEach(btn => btn.addEventListener('click', () => show(btn.dataset.screen)));
  $('back-from-difficulty').addEventListener('click', () => show('home'));
  $('back-from-task').addEventListener('click', () => {if(state.task?.course){state.rhtuFilter=state.task.topic;show('rhtu');}else show('home');});
  $('level-pill').addEventListener('click', () => show('profile'));
  $('check-btn').addEventListener('click', submit);
  $('hint-btn').addEventListener('click', hint);
  $('skip-btn').addEventListener('click', skip);
  $('next-btn').addEventListener('click', async () => {
    if (loadingTask) return;
    if (!state.task) return;
    const previous = state.task.course || null;
    state.topic=state.task.topic; state.difficulty=state.task.difficulty; state.course=previous;
    if (previous) state.course = {...previous, variant: previous.variant % previous.total + 1};
    if (!await newTask()) state.course = previous;
  });
  $('daily-open').addEventListener('click', openDaily);
  $('lessons-open').addEventListener('click', () => show('theory'));
  $('reveal-step').addEventListener('click', revealStep);
  document.querySelectorAll('[data-solution-tab]').forEach(btn => btn.addEventListener('click', () => switchSolutionTab(btn.dataset.solutionTab)));
  $('answer-input').addEventListener('keydown', e => { if (e.key === 'Enter') submit(); });
  loadProfile();
  loadDailyStatus();
})();
