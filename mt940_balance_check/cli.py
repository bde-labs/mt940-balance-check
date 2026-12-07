import sys
import json
from decimal import Decimal

LIMITS = {'read': 65537, 'file': 65536, 'entries': 200, 'info_lines': 6,
          'info_length': 65, 'entry_line': 200, 'continuation': 34,
          'amount': 15, 'reference': 16, 'account': 35, 'statement': 5, '65': 6}
SIGNS = {'C': 1, 'D': -1, 'RC': -1, 'RD': 1}
ALLOWED = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 /-?:().,\'+ '
TAGS = ('20', '21', '25', '28C', '60F', '60M', '61', '62F', '62M', '64', '65', '86')


def digits(s):
    return bool(s) and all('0' <= c <= '9' for c in s)


def capitals(s):
    return bool(s) and all('A' <= c <= 'Z' for c in s)


def reference(s, limit):
    return 0 < len(s) <= limit and all(c in ALLOWED for c in s)


def date(s, booking=False):
    if len(s) != (4 if booking else 6) or not digits(s):
        return None
    year = 2000 if booking else 2000 + int(s[:2])
    month, day = int(s[-4:-2]), int(s[-2:])
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if not 1 <= month <= 12 or not 1 <= day <= days[month - 1]:
        return None
    return tuple(int(s[i:i + 2]) for i in range(0, len(s), 2))


def amount(s):
    if len(s) > LIMITS['amount']:
        return None, None, 'amount-limit'
    parts = s.split(',')
    if len(parts) != 2 or not all(digits(p) for p in parts):
        return None, None, 'amount-form'
    return Decimal(s.replace(',', '.')), len(parts[1]), None


def tag_line(line):
    if len(line) < 4 or line[0] != ':' or not digits(line[1:3]):
        return None
    if line[3] == ':':
        return line[1:3], line[4:]
    if len(line) >= 5 and capitals(line[3]) and line[4] == ':':
        return line[1:4], line[5:]
    return None


def pages(text):
    first = next((line for line in text.split('\n') if line), '')
    segments = []
    block = first.startswith('{')
    if block:
        pos = 0
        while True:
            start = text.find('{4:', pos)
            if start < 0:
                break
            end = text.find('-}', start + 3)
            if end < 0:
                return None, 'block'
            body = text[start + 3:end]
            if body.endswith('\n'):
                body = body[:-1]
            segments.append((body, text.count('\n', 0, start + 3) + 1))
            pos = end + 2
        if not segments:
            return None, 'block'
    else:
        segments.append((text, 1))
    result = []
    for body, number in segments:
        current = []
        for line in body.split('\n'):
            if line == '$' or (not block and line == '-}'):
                if any(tag_line(x[1]) for x in current):
                    result.append(current)
                current = []
            else:
                if current or line:
                    current.append((number, line))
            number += 1
        if any(tag_line(x[1]) for x in current):
            result.append(current)
    return (result, None) if result else (None, 'tags')


class Checker:
    def __init__(self, restart):
        self.restart = restart
        self.findings = []
        self.chains = {}

    def add(self, line, code, rank=1, **extra):
        self.findings.append((line, rank, len(self.findings), dict(line=line, code=code, **extra)))

    def balance(self, value, line, page, opening=False):
        b = {'line': line, 'date': None, 'usable': False}
        def fail(code, **extra):
            self.add(line, code, **extra)
            return b
        if not value or value[0] not in ('C', 'D'):
            return fail('mark')
        b['mark'] = value[0]
        b['date'] = date(value[1:7])
        if b['date'] is None:
            return fail('date')
        currency = value[7:10]
        if len(currency) != 3 or not capitals(currency):
            return fail('currency')
        b['currency'] = currency
        if page['currency'] is None:
            page['currency'] = currency
        number, scale, error = amount(value[10:])
        if error:
            return fail(error)
        b['number'], b['scale'] = number * SIGNS[b['mark']], scale
        if opening:
            page['scale'] = scale
        if number == 0 and b['mark'] == 'D':
            return fail('zero-mark')
        if currency != page['currency']:
            return fail('currency')
        if not opening and page['scale'] is not None and scale != page['scale']:
            return fail('amount-scale', got=scale, want=page['scale'])
        b['usable'] = True
        return b

    def entry(self, value, line, page):
        def fail(code, **extra):
            self.add(line, code, **extra)
            page['entries_ok'] = False
        if len(value) > LIMITS['entry_line']:
            return fail('line-long', length=len(value))
        if date(value[:6]) is None:
            return fail('date')
        rest = value[6:]
        if len(rest) >= 5 and digits(rest[:5]):
            return fail('date')
        if len(rest) >= 4 and digits(rest[:4]) and (len(rest) == 4 or not digits(rest[4])):
            if date(rest[:4], True) is None:
                return fail('date')
            rest = rest[4:]
        mark = rest[:2] if rest[:2] in ('RC', 'RD') else rest[:1]
        if mark not in SIGNS:
            return fail('mark')
        rest = rest[len(mark):]
        if len(rest) >= 2 and capitals(rest[0]) and digits(rest[1]):
            if page['currency'] and rest[0] != page['currency'][2]:
                self.add(line, 'funds-code')
            rest = rest[1:]
        i = 0
        while i < len(rest) and rest[i] in '0123456789,.':
            i += 1
        number, scale, error = amount(rest[:i])
        if error:
            return fail(error)
        if number == 0 and mark != 'C':
            return fail('zero-mark')
        rest = rest[i:]
        if len(rest) < 4 or rest[0] not in 'NSF' or not all(capitals(c) or digits(c) for c in rest[1:4]):
            return fail('type-code')
        refs = rest[4:].split('//', 1)
        if not all(reference(r, LIMITS['reference']) for r in refs) or (len(refs) == 2 and '//' in refs[1]):
            return fail('reference')
        if page['scale'] is not None and scale != page['scale']:
            return fail('amount-scale', got=scale, want=page['scale'])
        page['sum'] += number * SIGNS[mark]

    def page(self, lines):
        p = {'currency': None, 'scale': None, 'entries_ok': True, 'sum': Decimal(0),
             'account': None, 'number': None, 'seq': None, 'omitted': False,
             'open': None, 'close': None, 'open_tag': None, 'close_tag': None,
             'reported': False, 'number_line': None}
        state, seen, current, continuations, info_count, count65, entries = 'S0', set(), None, 0, 0, 0, 0
        transitions = {'20': ('S0',), '21': ('S20',), '25': ('S20', 'S21'),
                       '28C': ('S25',), '60F': ('S28',), '60M': ('S28',),
                       '61': ('S60', 'S61', 'S86'), '62F': ('S60', 'S61', 'S86'),
                       '62M': ('S60', 'S61', 'S86'), '64': ('S62',),
                       '65': ('S62', 'S64', 'S65')}
        nextstate = {'20': 'S20', '21': 'S21', '25': 'S25', '28C': 'S28',
                     '60F': 'S60', '60M': 'S60', '61': 'S61', '62F': 'S62',
                     '62M': 'S62', '64': 'S64', '65': 'S65'}
        for line, text in lines:
            tag = tag_line(text)
            if tag is None:
                if current == 'ignored':
                    continue
                if current is None:
                    if text:
                        self.add(line, 'order', tag='text')
                    continue
                continuations += 1
                if current == '61':
                    if continuations == 1 and len(text) > LIMITS['continuation']:
                        self.add(line, 'line-long', length=len(text))
                    elif continuations == 2:
                        self.add(line, 'line-extra')
                elif current == '86':
                    info_count += 1
                    if info_count == LIMITS['info_lines'] + 1:
                        self.add(line, 'info-lines', count=info_count)
                    elif info_count <= LIMITS['info_lines'] and len(text) > LIMITS['info_length']:
                        self.add(line, 'info-long', length=len(text))
                elif continuations == 1:
                    self.add(line, 'line-extra')
                continue
            name, value = tag
            current, continuations = 'ignored', 0
            if name not in TAGS:
                self.add(line, 'unknown-tag', tag=name)
                continue
            if name in ('20', '21', '25', '28C') and name in seen:
                self.add(line, 'duplicate', tag=name)
                continue
            if (name.startswith('60') and p['open_tag']) or (name.startswith('62') and p['close_tag']):
                self.add(line, 'balance-tag', tag=name)
                continue
            if name == '64' and name in seen:
                self.add(line, 'balance-extra', tag=name)
                continue
            if name == '86':
                if entries > LIMITS['entries'] and state in ('S60', 'S61', 'S86'):
                    continue
                if state in ('S62', 'S64', 'S65'):
                    self.add(line, 'trailing-86')
                elif state in ('S60', 'S86'):
                    self.add(line, 'orphan-86')
                elif state == 'S61':
                    current, state, info_count = '86', 'S86', 1
                    if len(value) > LIMITS['info_length']:
                        self.add(line, 'info-long', length=len(value))
                else:
                    self.add(line, 'order', tag=name)
                continue
            if name == '61' and entries >= LIMITS['entries'] and state in transitions['61']:
                entries += 1
                if entries == LIMITS['entries'] + 1:
                    self.add(line, 'entry-limit')
                    p['entries_ok'] = False
                continue
            if state not in transitions[name]:
                self.add(line, 'order', tag=name)
                continue
            if name == '65' and count65 >= LIMITS['65']:
                self.add(line, 'balance-extra', tag=name)
                continue
            state, current = nextstate[name], name
            seen.add(name)
            if name in ('20', '21'):
                if not reference(value, LIMITS['reference']):
                    self.add(line, 'reference-' + name)
            elif name == '25':
                if reference(value, LIMITS['account']):
                    p['account'] = value
                else:
                    self.add(line, 'account')
            elif name == '28C':
                p['number_line'] = line
                parts = value.split('/')
                if len(parts) > 2 or any(not digits(x) or len(x) > LIMITS['statement'] for x in parts) or int(parts[0]) == 0:
                    self.add(line, 'statement-number')
                else:
                    p['number'] = int(parts[0])
                    p['omitted'] = len(parts) == 1
                    p['seq'] = int(parts[1]) if len(parts) == 2 else 1
            elif name in ('60F', '60M'):
                p['open_tag'] = name
                p['open'] = self.balance(value, line, p, True)
            elif name in ('62F', '62M'):
                p['close_tag'] = name
                p['close'] = self.balance(value, line, p)
            elif name in ('64', '65'):
                if name == '65':
                    count65 += 1
                self.balance(value, line, p)
            elif name == '61':
                entries += 1
                self.entry(value, line, p)
        first = next(n for n, s in lines if s)
        for key, present in (('20', '20' in seen), ('25', '25' in seen), ('28C', '28C' in seen), ('60', bool(p['open_tag'])), ('62', bool(p['close_tag']))):
            if not present:
                self.add(first, 'missing', rank=0, tag=key)
        self.chain(p)

    def chain(self, p):
        old = self.chains.get(p['account']) if p['account'] is not None else None
        op, close = p['open'], p['close']
        continuation = bool(old and p['number'] is not None and old['close_tag'] == '62M' and not old['reported'] and p['number'] == old['number'] and p['seq'] == old['seq'] + 1)
        if old and p['number'] is not None and not continuation:
            self.unclosed(old)
        if p['seq'] == 0:
            self.add(p['number_line'], 'sequence')
        elif p['number'] is not None and not continuation:
            if p['seq'] > 1:
                self.add(p['number_line'], 'sequence')
            restart = bool(self.restart and p['number'] == 1 and op and old and old['close'] and op['date'] and old['close']['date'] and op['date'][0] > old['close']['date'][0])
            if old and p['number'] != old['number'] + 1 and not restart:
                self.add(p['number_line'], 'statement-number')
        if op and ((continuation and p['open_tag'] != '60M') or (not continuation and p['open_tag'] == '60M')):
            self.add(op['line'], 'balance-tag', tag=p['open_tag'])
            op['usable'] = False
        if close and not continuation and p['omitted'] and p['close_tag'] == '62M':
            self.add(close['line'], 'balance-tag', tag='62M')
            close['usable'] = False
            p['reported'] = True
        if old and op and old['close']:
            prev = old['close']
            if op['usable'] and prev['usable'] and (op['number'] != prev['number'] or op['mark'] != prev['mark'] or op['currency'] != prev['currency']):
                self.add(op['line'], 'opening-gap', rank=2, stated_mark=op['mark'], stated_amount=fmt(abs(op['number']), op['scale']), stated_currency=op['currency'], previous_mark=prev['mark'], previous_amount=fmt(abs(prev['number']), prev['scale']), previous_currency=prev['currency'])
            if op['date'] and prev['date'] and op['date'] < prev['date']:
                self.add(op['line'], 'date-order', rank=2)
        if op and close:
            if op['date'] and close['date'] and close['date'] < op['date']:
                self.add(close['line'], 'date-order', rank=2)
            if op['usable'] and close['usable'] and p['scale'] is not None and p['entries_ok']:
                total = op['number'] + p['sum']
                if total != close['number']:
                    self.add(close['line'], 'closing-mismatch', rank=2, stated_mark=sign(close['number']), stated_amount=fmt(abs(close['number']), close['scale']), computed_mark=sign(total), computed_amount=fmt(abs(total), p['scale']), difference=fmt(close['number'] - total, p['scale']))
        if p['account'] is not None and p['number'] is not None and p['seq'] != 0:
            self.chains[p['account']] = p

    def unclosed(self, p):
        if p['close_tag'] == '62M' and not p['reported']:
            self.add(p['close']['line'], 'balance-tag', rank=2, tag='62M')
            p['reported'] = True


def sign(value):
    return 'D' if value < 0 else 'C'


def fmt(value, scale):
    return format(value, '.' + str(scale) + 'f').replace('.', ',')


def human(f):
    code = f['code']
    result = 'line {} {}'.format(f['line'], code)
    if 'tag' in f:
        result += ' ' + f['tag']
    elif code == 'amount-scale':
        result += ' got {} want {}'.format(f['got'], f['want'])
    elif code == 'info-lines':
        result += ' {}'.format(f['count'])
    elif 'length' in f:
        result += ' {}'.format(f['length'])
    elif code == 'closing-mismatch':
        result += ' stated {stated_mark} {stated_amount} computed {computed_mark} {computed_amount} difference {difference}'.format(**f)
    elif code == 'opening-gap':
        result += ' stated {stated_mark} {stated_amount} {stated_currency} previous {previous_mark} {previous_amount} {previous_currency}'.format(**f)
    return result


def default_open(path):
    with open(path, 'rb') as stream:
        return stream.read(LIMITS['read'])


def main(argv=None, stdout=None, stderr=None, opener=None):
    argv = sys.argv[1:] if argv is None else argv
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    opener = default_open if opener is None else opener
    def unreadable(reason):
        stderr.write('unreadable ' + reason + '\n')
        return 2
    if not isinstance(argv, list) or any(not isinstance(a, str) for a in argv):
        return unreadable('argv')
    args = list(argv)
    json_mode = bool(args and args[0] == '--json')
    if json_mode:
        args.pop(0)
    restart = bool(args and args[0] == '--year-restart')
    if restart:
        args.pop(0)
    if len(args) != 1 or not args[0] or (args[0].startswith('-') and args[0] != '-'):
        return unreadable('argv')
    try:
        data = opener(args[0])
    except (OSError, UnicodeError, RecursionError):
        return unreadable('io')
    if not isinstance(data, bytes):
        return unreadable('io')
    if len(data) > LIMITS['file']:
        return unreadable('size')
    data = data.replace(b'\r\n', b'\n')
    if b'\r' in data:
        return unreadable('cr')
    if b'\0' in data:
        return unreadable('nul')
    try:
        text = data.decode('utf-8')
    except UnicodeError:
        return unreadable('utf8')
    if any(c != '\n' and not (' ' <= c <= '~') for c in text):
        return unreadable('char')
    if text.endswith('\n'):
        text = text[:-1]
    if not text.strip(' \n'):
        return unreadable('empty')
    parsed, error = pages(text)
    if error:
        return unreadable(error)
    checker = Checker(restart)
    for page in parsed:
        checker.page(page)
    for previous in checker.chains.values():
        checker.unclosed(previous)
    findings = [f[3] for f in sorted(checker.findings, key=lambda f: f[:3])]
    verdict = 'findings' if findings else 'clean'
    if json_mode:
        output = json.dumps({'count': len(findings), 'findings': findings, 'verdict': verdict}, sort_keys=True, separators=(',', ':')) + '\n'
    else:
        output = ''.join(human(f) + '\n' for f in findings) + 'verdict ' + verdict + (' ' + str(len(findings)) if findings else '') + '\n'
    stdout.write(output)
    return 1 if findings else 0
