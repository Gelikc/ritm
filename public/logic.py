"""Прикладные правила Ритма: CPython/Pyodide, без ИИ и генерации текста."""
import copy, hashlib, html, json, random, re, uuid
import xml.etree.ElementTree as ET
from datetime import date, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
TOPICS = ['Технологии','Наука','Культура','Спорт','Экономика','Путешествия','Здоровье','Общество']
CARDS = [('Звезда','Найдите время для идеи, которая вас вдохновляет.'),('Солнце','Заметьте то, что уже приносит вам радость.'),('Маг','Сделайте первый шаг, используя свои умения.'),('Мир','Завершите небольшое дело и отпразднуйте результат.'),('Сила','Спокойствие и терпение помогут двигаться дальше.'),('Отшельник','Подарите себе время без информационного шума.')]
AFFIRMATIONS = ['Я двигаюсь в своём ритме. И этого достаточно.','Сегодня я выбираю то, что наполняет меня.','Маленькие шаги создают большие перемены.','Я могу начать заново в любой момент.','Моё внимание — мой самый ценный ресурс.']
HOROSCOPES = ['Сегодня полезно сосредоточиться на одном деле и дать себе достаточно времени.','В разговоре найдётся новая идея. Прислушайтесь к себе и собеседнику.','День подходит для небольших перемен и спокойного планирования.']
def fresh():
    return dict(id=str(uuid.uuid4()),name='',birth='',interests=[],habits=[],votes={},affinity={},saved=[],read=[],rituals={},events={})
def birth_info(birth,today):
    invalid = dict(valid=False,error='Введите существующую дату от 01.01.1900 до сегодняшнего дня.',ageText='',zodiac='Ваш знак')
    try:
        b,t=date.fromisoformat(birth),date.fromisoformat(today)
    except ValueError:
        return invalid
    if not date(1900,1,1)<=b<=t: return invalid
    age=t.year-b.year-((t.month,t.day)<(b.month,b.day))
    suffix='лет' if 11<=age%100<=14 else 'год' if age%10==1 else 'года' if 2<=age%10<=4 else 'лет'
    signs=['Козерог','Водолей','Рыбы','Овен','Телец','Близнецы','Рак','Лев','Дева','Весы','Скорпион','Стрелец']
    sign=signs[(b.month-1+(b.day>[19,18,20,19,20,20,22,22,22,22,21,21][b.month-1]))%12]
    return dict(valid=True,error='',ageText=f'{age} {suffix}',zodiac=sign)
def mutate(profile,a,today):
    p=copy.deepcopy(profile); kind=a['type']
    if kind=='profile':
        info=birth_info(a['birth'],today)
        if not info['valid']: raise ValueError(info['error'])
        name=a['name'].strip()
        if not name or len(name)>50: raise ValueError('Укажите имя длиной до 50 символов.')
        p.update(name=name,birth=a['birth'])
    elif kind=='interest':
        t=a['topic']
        if t not in TOPICS: raise ValueError('Неизвестный интерес.')
        p['interests']=[x for x in p['interests'] if x!=t] if t in p['interests'] else p['interests']+[t]
    elif kind in ('vote','read'):
        n=a['news']
        if kind=='vote':
            v=a['value']
            if v not in (-1,1): raise ValueError('Некорректная реакция.')
            p['votes'][n['id']]=0 if p['votes'].get(n['id'])==v else v
        elif n['id'] not in p['read']: p['read'].append(n['id'])
        p.setdefault('events',{})[n['id']]=n['category'];p['affinity']={}
    elif kind=='reset': p.update(votes={},read=[],affinity={},events={})
    elif kind=='save':
        nid=a['id'];p['saved']=[x for x in p['saved'] if x!=nid] if nid in p['saved'] else p['saved']+[nid]
    elif kind=='add_habit':
        name=a['name'].strip()
        if not name or len(name)>70: raise ValueError('Введите привычку длиной до 70 символов.')
        p['habits'].append(dict(id=str(uuid.uuid4()),name=name,days=[]))
    elif kind=='remove_habit': p['habits']=[h for h in p['habits'] if h['id']!=a['id']]
    elif kind=='habit':
        day=date.fromisoformat(a['day']).isoformat()
        for h in p['habits']:
            if h['id']==a['id']: h['days']=[d for d in h['days'] if d!=day] if day in h['days'] else h['days']+[day]
    elif kind in ('tarot','dice'):
        day=date.fromisoformat(a['day']).isoformat();r=p['rituals'].setdefault(day,{})
        if kind not in r: r[kind]=random.randrange(len(CARDS)) if kind=='tarot' else random.randint(1,6)
    else: raise ValueError('Неизвестное действие.')
    return p

def category(text,source):
    rules=[('Спорт',r'\b(?:спорт|футбол|хоккей|турнир|чемпион|ufc|олимпийск)'),('Наука',r'наук|учен|учён|исследован|космос|планет|телескоп|физик|биолог'),('Здоровье',r'здоров|медицин|врач|болезн|лечени'),('Технологии',r'технолог|программ|робот|нейросет|интеллект|компьютер|смартфон|разработ|микросхем|софт'),('Культура',r'музе|театр|кино|выставк|фильм|артист|книг|музык'),('Путешествия',r'турист|путешеств|курорт|авиарейс|отел'),('Экономика',r'эконом|банк|бизнес|рубл|инвест|рынок|финанс|акци[яийю]|нефт|доллар')]
    for topic,pattern in rules:
        if re.search(pattern,text.lower()) or (topic=='Наука' and source=='Наука и жизнь') or (topic=='Технологии' and source=='Хабр'): return topic
    return 'Общество'
def parse_feeds(data):
    items,failed,seen=[],list(data.get('failed',[])),set()
    clean=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',s or ''))).strip()
    for feed in data.get('feeds',[]):
        source=feed['source']
        try:
            xml=feed['xml']
            if len(xml)>4000000 or '<!ENTITY' in xml.upper(): raise ValueError('Недопустимый RSS')
            root=ET.fromstring(xml);valid=0
            for entry in root.findall('.//item')[:35]:
                title,url=clean(entry.findtext('title')),clean(entry.findtext('link'))
                try:
                    dt=parsedate_to_datetime(clean(entry.findtext('pubDate')))
                    if dt.tzinfo is None: dt=dt.replace(tzinfo=timezone.utc)
                except (ValueError,TypeError,OverflowError): continue
                if not title or urlparse(url).scheme not in ('https','http') or not urlparse(url).netloc: continue
                valid+=1
                if url in seen: continue
                seen.add(url);summary=clean(entry.findtext('description'))[:600]
                items.append(dict(id=url,title=title,url=url,date=dt.astimezone(timezone.utc).isoformat(),summary='' if summary==title else summary,source=source,category=category(title+' '+clean(entry.findtext('category')),source)))
            if not valid: failed.append(source)
        except (ET.ParseError,ValueError): failed.append(source)
    return dict(items=sorted(items,key=lambda n:n['date'],reverse=True),failed=list(dict.fromkeys(failed)))
def view(a):
    p,day=a['profile'],a['day'];info=birth_info(p['birth'],a['today'])
    cats={n['id']:n['category'] for n in a['news']};cats.update(p.get('events',{}));rows=[]
    for topic in TOPICS:
        likes=sum(v==1 and cats.get(k)==topic for k,v in p['votes'].items())
        dislikes=sum(v==-1 and cats.get(k)==topic for k,v in p['votes'].items())
        reads=sum(cats.get(k)==topic for k in set(p['read']))
        interest=5 if topic in p['interests'] else 0
        behavior=round(max(-8,min(8,2*(likes-dislikes)+.4*reads)),1)
        rows.append(dict(topic=topic,interest=interest,likes=likes,dislikes=dislikes,reads=reads,behavior=behavior))
    weights={r['topic']:r for r in rows};ranked=[]
    for n in a['news']:
        if a.get('filter','Для вас') not in ('Для вас',n['category']): continue
        if a.get('savedOnly') and n['id'] not in p['saved']: continue
        if a.get('query','').casefold() not in (n['title']+' '+n['source']).casefold(): continue
        w=weights.get(n['category'],dict(interest=0,behavior=0));vote=p['votes'].get(n['id'],0)*6
        score=round(w['interest']+w['behavior']+vote,1)
        reason=f"Интерес +{w['interest']} · действия по теме {w['behavior']:+g} · реакция {vote:+g} = {score:g}"
        ranked.append(dict(n,score=score,reason=reason))
    ranked.sort(key=lambda n:(n['score'],n['date'],n['id']),reverse=True)
    seed=int(hashlib.sha256((day+p['birth']).encode()).hexdigest(),16);r=p['rituals'].get(day,{});tarot=r.get('tarot')
    return dict(info=info,list=ranked,weights=rows,completed=sum(day in h['days'] for h in p['habits']),affirmation=AFFIRMATIONS[seed%len(AFFIRMATIONS)],horoscope=HOROSCOPES[seed%len(HOROSCOPES)],tarot=CARDS[tarot] if isinstance(tarot,int) and 0<=tarot<len(CARDS) else None)
def dispatch(raw):
    try:
        a=json.loads(raw);op=a['op']
        if op=='fresh': result=fresh()
        elif op=='mutate': result=mutate(a['profile'],a['action'],a['today'])
        elif op=='feeds': result=parse_feeds(a['data'])
        elif op=='view': result=view(a)
        elif op=='birth': result=birth_info(a['birth'],a['today'])
        else: raise ValueError('Неизвестная операция.')
        return json.dumps(dict(result=result),ensure_ascii=False)
    except (ValueError,KeyError,TypeError) as exc: return json.dumps(dict(error=str(exc)),ensure_ascii=False)
