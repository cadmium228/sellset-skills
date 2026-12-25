"""Rank an in-memory Sound Studio catalogue without opening audio files."""
import math
import re

from bank import cached


# Russian stems cover case endings. English aliases match whole tokens only.
_FORMS = {
    'click': 'щелч щелк клик нажат clicks clicking', 'button': 'кноп buttons', 'mouse': 'мыш',
    'tap': 'тап taps tapping', 'finger': 'палец пальц fingers', 'toggle': 'переключ тумблер',
    'swipe': 'свайп смах swipes',
    'ui': 'интерф interface', 'soft': 'тих мяг нежн quiet gentle subtle', 'light': 'легк легч',
    'short': 'корот кратк brief', 'long': 'длин долг', 'fast': 'быстр скорост quick',
    'reverse': 'обратн наоборот реверс reversed backwards backward', 'slow': 'медлен',
    'hard': 'жестк резк', 'strong': 'мощн сильн', 'heavy': 'тяж', 'deep': 'глубок',
    'thud': 'глух приглуш muffled dull thuds', 'loud': 'громк', 'bright': 'ярк', 'sharp': 'остр',
    'whoosh': 'пролет свист вжух вуш вууш взмах whooshes whooshing woosh swoosh swooshes',
    'transition': 'переход transitions', 'zoom': 'зум наезд', 'pop': 'появ хлоп лоп pops',
    'bubble': 'пузыр', 'impact': 'удар impacts hit hits hitting', 'knock': 'стук стуч knocks knocking',
    'drop': 'паден drops dropped dropping', 'land': 'призем landing',
    'bass': 'бас', 'boom': 'бум booms', 'riser': 'нараст райзер risers', 'rewind': 'откат перемот',
    'step': 'шаг ходьб поступ топот footstep footsteps steps walk walking', 'jump': 'прыж',
    'rain': 'дожд', 'wind': 'ветер ветр', 'thunder': 'гром', 'street': 'улиц', 'water': 'вод',
    'ambience': 'фон ambient ambiance', 'room': 'комнат', 'coin': 'монет coins',
    'victory': 'побед', 'achievement': 'достиж', 'reward': 'награ', 'error': 'ошиб',
    'success': 'успех успеш', 'notification': 'уведом notifications notify', 'message': 'сообщ',
    'confirm': 'подтверж confirmation', 'bell': 'звон колокол bells', 'ding': 'динь',
    'tick': 'тик ticks ticking', 'timer': 'таймер', 'glitch': 'глитч помех сбой glitches',
    'typing': 'печат набор typed', 'keyboard': 'клавиат', 'key': 'клавиш keys', 'text': 'текст',
    'paper': 'бумаг бумаж papers', 'pencil': 'карандаш', 'chalk': 'мел', 'book': 'книг',
    'page': 'страниц pages', 'wood': 'дерев древес доск досок wooden', 'floor': 'полу пола полом',
    'grass': 'трав', 'snow': 'снег', 'gravel': 'грави', 'sand': 'песок песк', 'carpet': 'ковер ковр',
    'glass': 'стекл стекол бокал стакан glasses', 'clink': 'звяк чокан дзынь clinks clinking',
    'rustle': 'шурш шелест шорох rustling rustles rustled', 'tear': 'разрыв рван tearing',
    'fabric': 'ткан cloth', 'plastic': 'пластик', 'metal': 'металл metallic', 'stone': 'камен камн',
    'door': 'двер doors', 'lock': 'замок замк', 'open': 'откры opening', 'close': 'закры closing',
    'slide': 'скольж sliding', 'touch': 'касани', 'applause': 'аплод', 'sparkle': 'сверк',
    'magic': 'магич маги', 'logo': 'логотип', 'camera': 'фото камер', 'shutter': 'затвор',
    'zipper': 'молни', 'ice': 'лед льд', 'cat': 'кошк', 'dog': 'собак', 'bird': 'птиц birds',
}
_ALIASES = {word: key for key, forms in _FORMS.items() for word in forms.split()}
_STEMS = sorted((s for s in _ALIASES if s[0] >= 'а'), key=len, reverse=True)
_STOP = set('звук звуки звука звуков звуком звуковой эффект эффекта эффекты из для по в на с и от при о об '
            'sfx sound sounds effect effects the a an of for and on'.split())
_MODIFIERS = set('soft light short long fast reverse slow hard strong heavy deep loud firm medium '
                 'small big bright clear sharp low high thud'.split())
_EVENTS = set('step click whoosh impact knock rustle clink shutter'.split())
_OBJECTS = set('wood glass paper metal stone plastic fabric ice button mouse'.split())
_SPEECH = re.compile(r'\b(voice(?:over)?|speech|spoken|speaking|dialog(?:ue)?|narration|vo)\b', re.I)


def _word(token):
    if token[0] >= 'а':
        return next((_ALIASES[s] for s in _STEMS if token.startswith(s)), token)
    return _ALIASES.get(token, token)


def _words(text):
    return {_word(w) for w in re.findall('[a-zа-я0-9]+', text.lower().replace('ё', 'е'))}


def _query(text):
    wanted, excluded = set(), set()
    negative = False
    for word in re.findall(r'(?<!\S)-|[a-zа-я0-9]+', text.lower().replace('ё', 'е')):
        if word in ('без', 'не', 'кроме', 'without', 'no', 'not', 'non', '-'):
            negative = True
        elif word not in _STOP:
            (excluded if negative else wanted).add(_word(word))
            negative = False
    if {'bell', 'glass'} <= wanted:
        wanted = wanted - {'bell'} | {'clink'}
    if 'reverse' in wanted:
        wanted.discard('сторону')
    return wanted, excluded


def ranked(bank, args) -> list[dict]:
    query, excluded = _query(args.query)
    core = query - _MODIFIERS
    if 'thud' in query and re.search(r'\bthuds?\b', args.query, re.I):
        core.add('impact')
        query.add('impact')
    if not core and 'reverse' in query:
        core.add('reverse')
    if not core or args.limit <= 0:
        return []
    events, objects = core & _EVENTS, core & _OBJECTS
    matches = []
    for key, e in bank.items():
        if args.bank and not key.startswith(args.bank + ':'):
            continue
        if args.recorded and e['origin'] != 'recording':
            continue
        primary = _words(key.partition(':')[2] + ' ' + e['title'])
        labels = _words(e['category'] + ' ' + ' '.join(e.get('tags', [])))
        if ('short' in query or 'short' in excluded) and {'whoosh', 'fast'} <= primary:
            primary.add('short')
        named = primary | labels
        direct = named | _words(e['desc'])
        if {'thud', 'knock'} & named:
            direct.add('impact')
        if excluded & direct or ('reverse' in query and 'reverse' not in direct):
            continue
        if (events and not events & direct) or (objects and not objects & direct):
            continue
        # Musical scale steps and instructions like “next step” are not footsteps.
        if 'step' in query and 'tone' not in query and ('step' not in named or 'tone' in named):
            continue
        hits = query & direct
        # Suggested uses can describe a scene, but not the sound's speed or timbre.
        if core - direct:
            hits |= core & _words(' '.join(e.get('use', [])))
        if not core & hits or (args.strict and hits != query):
            continue
        score = 5 * len(query & primary) + 2 * len(query & labels) + len(query & direct)
        if 'reverse' in direct and 'reverse' not in query:
            score -= 6
        if 'whoosh' in query and not query.intersection({'hard', 'strong', 'firm'}):
            score += int('soft' in primary)
        score += int(key.startswith('bart:kit-'))
        if args.voice:
            score += 4 + e.get('voice_db', -4)
            if _SPEECH.search(' '.join(e.get('avoid', []))):
                score -= 10
        length = e['takes'][0]['samples'] / 48000
        if args.seconds is not None:
            low, high = e.get('fits') or (length, length)
            score -= min(10, 4 * abs(math.log(max(low, min(high, args.seconds)) / args.seconds)))
        matches.append((-len(core & hits), -len(hits), -score, len(primary), key, length, sorted(query - hits)))

    rows = []
    for _, _, _, _, key, length, missing in sorted(matches)[:args.limit]:
        e = bank[key]
        row = dict(id=key, title=e['title'], seconds=round(length, 4), takes=len(e['takes']),
                   local=all(cached(take['sha256']) for take in e['takes']), origin=e['origin'],
                   sync=e.get('sync', {}).get('meets', 'auto'), missing=missing)
        if args.details:
            row.update({k: v for k, v in e.items() if k not in ('id', 'takes', 'range', 'archive')})
        rows.append(row)
    return rows
