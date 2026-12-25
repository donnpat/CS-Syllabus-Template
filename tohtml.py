#!/usr/bin/env python3
"""tohtml.py -- build an accessible HTML version of a syllabus from the same LaTeX sources.

    python3 tohtml.py cs434.tex [more.tex ...]      # writes html/cs434.html

The HTML uses only inline styles, so the part between <body> and </body> can be pasted into a
Canvas page (HTML editor) and keeps its look; Canvas removes <style> blocks but keeps inline
styles. Headings, lists, and tables are real HTML elements (h1-h3, ul/ol, th with scope), so screen
readers can navigate them.

It understands the commands that osusyllabus.cls defines plus ordinary text markup (\\emph,
\\textbf, \\href, itemize, math symbols, ...). Shared text is read from the same files as the PDF:
instructor.tex, policies.tex, ai-policy.tex, university.tex, calendar.tex, and the \\activelearning,
\\profdev and \\abetkey definitions in osusyllabus.cls. A command it does not know is reported and
its arguments are kept as text.
"""
import datetime
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- style (inline, Canvas-safe)
ACCENT = '#D73F09'          # Beaver Orange: 4.6:1 on white
ACCENT_DARK = '#9C2D06'     # darker orange for small text on tinted backgrounds
INK = '#222222'
MUTED = '#5F5F5F'           # 6:1 on white, 5.4:1 on the panel gray
PANEL = '#F4F4F4'
LINE = '#D6D6D6'
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"

S = {
    'body': "font-family:Georgia,'Times New Roman',serif;color:%s;line-height:1.5;font-size:16px;"
            "max-width:820px;margin:0 auto;padding:16px;" % INK,
    'p': 'margin:0 0 10px 0;',
    'h1': 'font-family:%s;font-size:28px;margin:4px 0 0 0;color:%s;' % (SANS, INK),
    'h2': 'font-family:%s;font-size:22px;color:%s;border-bottom:2px solid %s;padding-bottom:2px;'
          'margin:28px 0 10px 0;' % (SANS, ACCENT, ACCENT),
    'h3': 'font-family:%s;font-size:18px;color:%s;margin:18px 0 6px 0;' % (SANS, INK),
    'a': 'color:%s;text-decoration:underline;' % ACCENT_DARK,
    'panel': 'background:%s;border-radius:4px;padding:10px 14px;margin:10px 0 14px 0;' % PANEL,
    'outcomes': 'background:%s;border-left:4px solid %s;padding:10px 14px;margin:16px 0 14px 0;' % (PANEL, ACCENT),
    'boxtitle': 'font-family:%s;font-weight:bold;margin:0 0 6px 0;' % SANS,
    'table': 'border-collapse:collapse;width:100%;margin:6px 0 10px 0;font-size:15px;',
    'th': 'font-family:%s;font-size:13px;text-transform:uppercase;letter-spacing:0.03em;'
          'text-align:left;padding:5px 8px;' % SANS,
    'td': 'padding:4px 8px;vertical-align:top;',
    'small': 'font-size:13px;color:%s;' % MUTED,
}


def a(url, text):
    return '<a href="%s" style="%s">%s</a>' % (html.escape(url, True), S['a'], text)


# ---------------------------------------------------------------- LaTeX reading helpers
def strip_comments(s):
    """Remove % comments the way TeX does (the newline and the next line's indent go too)."""
    return re.sub(r'(?<!\\)%[^\n]*\n[ \t]*', '', s + '\n')


def read_group(s, i):
    """s[i] == '{': return (content, index after the closing brace)."""
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError('unbalanced braces near: ' + s[i:i + 60])


def skip_ws(s, i):
    while i < len(s) and s[i] in ' \t\n':
        i += 1
    return i


def read_arg(s, i):
    """Mandatory argument: a {group} or a single token."""
    i = skip_ws(s, i)
    if i < len(s) and s[i] == '{':
        return read_group(s, i)
    if i < len(s) and s[i] == '\\':
        m = re.match(r'\\([A-Za-z@]+|.)', s[i:])
        return m.group(0), i + len(m.group(0))
    return s[i:i + 1], i + 1


def read_opt(s, i):
    """Optional [argument] or None."""
    j = skip_ws(s, i)
    if j < len(s) and s[j] == '[':
        depth = 0
        k = j
        while k < len(s):
            if s[k] == '{':
                depth += 1
            elif s[k] == '}':
                depth -= 1
            elif s[k] == ']' and depth == 0:
                return s[j + 1:k], k + 1
            k += 1
    return None, i


def find_env_end(s, i, name):
    """i is just after \\begin{name}; return (body, index after \\end{name})."""
    depth = 1
    pat = re.compile(r'\\(begin|end)\{' + re.escape(name) + r'\}')
    for m in pat.finditer(s, i):
        depth += 1 if m.group(1) == 'begin' else -1
        if depth == 0:
            return s[i:m.start()], m.end()
    raise ValueError('no \\end{%s}' % name)


def macro_body(src, name):
    """Body of \\newcommand\\name[n]{...} in the class file."""
    m = re.search(r'\\newcommand\\' + name + r'(\[\d\])?\{', src)
    body, _ = read_group(src, m.end() - 1)
    return strip_comments(body).strip()


def fields(src):
    """\\field{value} assignments at the top level of a preamble."""
    out = {}
    for m in re.finditer(r'\\(coursenumber|coursetitle|tagline|term|sectionnumber|credits|meetings|'
                         r'location|prerequisites|instructor|pronouns|office|officehours|email|'
                         r'altemail|discussion|campus|department|revision|aidetails)\s*\{', src):
        out[m.group(1)], _ = read_group(src, m.end() - 1)
    m = re.search(r'\\coursesite\s*\{', src)
    if m:
        name, j = read_group(src, m.end() - 1)
        url, _ = read_arg(src, j)
        out['sitename'], out['siteurl'] = name, url
    m = re.search(r'\\syllabusset\s*\{', src)
    if m:
        body, _ = read_group(src, m.end() - 1)
        for part in split_top(body, ','):
            if '=' in part:
                k, v = part.split('=', 1)
                v = v.strip()
                if v.startswith('{') and v.endswith('}'):
                    v = v[1:-1]
                out['set:' + k.strip()] = v.strip()
    return out


def split_top(s, sep):
    """Split on sep outside braces."""
    parts, depth, cur = [], 0, ''
    for c in s:
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        if c == sep and depth == 0:
            parts.append(cur)
            cur = ''
        else:
            cur += c
    parts.append(cur)
    return parts


# ---------------------------------------------------------------- calendar
def load_calendar():
    src = strip_comments(open(os.path.join(HERE, 'calendar.tex')).read())
    terms = {}
    for m in re.finditer(r'\\osuterm\s*\{', src):
        name, j = read_group(src, m.end() - 1)
        start, j = read_arg(src, j)
        hols_src, j = read_arg(src, j)
        hols = []
        for h in re.finditer(r'\\holiday\s*\{([\d-]+)\}\s*(?:\[([\d-]+)\])?\s*\{', hols_src):
            hname, _ = read_group(hols_src, h.end() - 1)
            d1 = datetime.date(*map(int, h.group(1).split('-')))
            d2 = datetime.date(*map(int, h.group(2).split('-'))) if h.group(2) else d1
            hols.append((d1, d2, hname))
        terms[name.strip()] = (datetime.date(*map(int, start.split('-'))), hols)
    return terms


def fmt_day(d):
    return '%s %d' % (d.strftime('%b'), d.day)


# ---------------------------------------------------------------- the converter
MATH = {r'\Omega': 'Ω', r'\Theta': 'Θ', r'\theta': 'θ', r'\le': '≤', r'\leq': '≤', r'\ge': '≥',
        r'\geq': '≥', r'\times': '×', r'\cdot': '·', r'\log': 'log', r'\infty': '∞', r'\ne': '≠',
        r'\neq': '≠', r'\to': '→', r'\rightarrow': '→', r'\in': '∈', r'\pm': '±', r'\lg': 'lg'}
SIMPLE = {'&': '&amp;', '%': '%', '$': '$', '#': '#', '_': '_', '{': '{', '}': '}', ',': '&#8201;',
          ' ': ' ', '\n': ' ', '\\': '<br>', ';': ' ', ':': ' ', '!': '', '/': ''}
WORDS = {'textperiodcentered': '·', 'enspace': ' ', 'quad': '&emsp;', 'qquad': '&emsp;&emsp;',
         'ldots': '…', 'dots': '…', 'dag': '†', 'textbullet': '•', 'newline': '<br>',
         'LaTeX': 'LaTeX', 'TeX': 'TeX', 'hfill': ' ', 'nobreak': '', 'noindent': '', 'relax': '',
         'unskip': '', 'ignorespaces': '', 'nopagebreak': '', 'centering': '', 'raggedright': '',
         'small': '', 'footnotesize': '', 'scriptsize': '', 'large': '', 'Large': '', 'normalsize': '',
         'itshape': '', 'bfseries': '', 'sffamily': '', 'normalfont': '', 'clearpage': '',
         'newpage': '', 'leavevmode': '', 'phantomsection': '', 'makeatletter': '', 'makeatother': ''}
DROP_1ARG = {'vspace', 'hspace', 'label', 'color', 'pagebreak', 'needspace', 'pdfbookmark'}
ICONS = re.compile(r'fa[A-Z][A-Za-z]*\*?')

BLOCK = '\x00'


def block(h):
    return BLOCK + h + BLOCK


def paragraphs(marked, single_bare=False):
    """Turn converter output (text with \\x00-marked blocks) into HTML paragraphs."""
    parts = marked.split(BLOCK)
    out = []
    for k, part in enumerate(parts):
        if k % 2:
            out.append(part)
            continue
        for para in re.split(r'\n\s*\n', part):
            para = re.sub(r'\s+', ' ', para).strip()
            if para:
                out.append(('<p style="%s">' % S['p']) + para + '</p>')
    if single_bare and len(out) == 1 and out[0].startswith('<p '):
        return out[0][out[0].index('>') + 1:-4]
    return '\n'.join(out)


class Syllabus:
    def __init__(self, path):
        self.path = path
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.cls = open(os.path.join(HERE, 'osusyllabus.cls')).read()
        self.warnings = []
        course = strip_comments(open(path).read())
        pre, body = course.split(r'\begin{document}', 1)
        self.body = body.split(r'\end{document}', 1)[0]
        self.src = pre
        self.f = fields(strip_comments(open(os.path.join(HERE, 'instructor.tex')).read()))
        self.f.setdefault('prerequisites', 'None')
        self.f.update(fields(pre))
        self.level = self.f.get('set:ai', 'none')
        self.calendar = load_calendar()
        self.components = []   # (name, count, weight)
        self.collect_components()

    def warn(self, msg):
        if msg not in self.warnings:
            self.warnings.append(msg)

    # -------------------------------------------------- shared sources
    def expand_shared(self, text):
        """Replace the shared-file commands with their LaTeX source."""
        text = text.replace(r'\activelearning', macro_body(self.cls, 'activelearning'))
        prof = macro_body(self.cls, 'profdev')
        text = re.sub(r'\\profdev\s*\{([^}]*)\}', lambda m: prof.replace('#1', m.group(1)), text)
        text = re.sub(r'\\courseoutcomes\s*(\[[^\]]*\])?\s*\{([^}]*)\}',
                      lambda m: r'\begin{outcomes}' + (m.group(1) or '') + self.outcomes_file(m.group(2))
                      + r'\end{outcomes}', text)
        text = text.replace(r'\coursepolicies', r'\clearpage' + self.policies())
        text = text.replace(r'\universitystatements',
                            r'\clearpage' + strip_comments(open(os.path.join(HERE, 'university.tex')).read())
                            + r'\REVLINE')
        return text

    def outcomes_file(self, name):
        path = os.path.join(HERE, 'outcomes', name + '.tex')
        if not os.path.exists(path):
            self.warn('outcomes/%s.tex is missing' % name)
            return r'\item \fillin{outcomes/%s.tex is missing}' % name
        return strip_comments(open(path).read())

    def policies(self):
        src = strip_comments(open(os.path.join(HERE, self.f.get('set:policies', 'policies') + '.tex')).read())
        for name in ('lateexceptions', 'drillquiznote', 'collaborationnotes'):
            m = re.search(r'\\renewcommand\*?\s*\{?\\' + name + r'\}?\s*\{', self.src)
            body = read_group(self.src, m.end() - 1)[0] if m else macro_body(self.cls, name)
            src = src.replace('\\' + name, body.rstrip('%'))
        return src.replace(r'\input{ai-policy.tex}', self.ai_policy())

    def ai_policy(self):
        src = open(os.path.join(HERE, 'ai-policy.tex')).read()
        defaults = {}
        for key in ('aimay', 'aimaynot'):
            m = re.search(r'\\def\\syl@' + key + r'\{', src)
            defaults[key], _ = read_group(src, m.end() - 1)
        src = strip_comments(src[src.index(r'\subsection{Artificial'):])
        # keep only this course's level
        out, i = '', 0
        for m in re.finditer(r'\\(?:ifdefstring\{\\syl@ailevel\}|syl@ailevelis)\{(\w+)\}\{', src):
            if m.start() < i:
                continue
            out += src[i:m.start()]
            yes, j = read_group(src, m.end() - 1)
            _, j = read_arg(src, j)
            if m.group(1) == self.level or (self.level == 'all' and 'ailevelis' in m.group(0)):
                out += yes
            i = j
        out += src[i:]
        may = self.f.get('set:ai may') or defaults['aimay']
        maynot = self.f.get('set:ai may not') or defaults['aimaynot']
        details = self.f.get('aidetails', '')
        out = out.replace(r'\syl@aimaynot', maynot).replace(r'\syl@aimay', may)
        conds = {r'\ifsyl@aimaterials': self.f.get('set:ai instructor materials', 'false') == 'true',
                 r'\ifsyl@aifeedback': self.f.get('set:ai instructor feedback', 'false') == 'true',
                 r'\ifx\syl@aidetails\@empty': not details.strip()}
        out = resolve_ifs(out, conds)
        return out.replace(r'\syl@aidetails', details)

    def collect_components(self):
        text = self.expand_shared(self.body)
        for m in re.finditer(r'\\begin\{component\}', text):
            name, j = read_arg(text, m.end())
            count, j = read_opt(text, j)
            weight, j = read_arg(text, j)
            self.components.append((name, count or '', weight))

    # -------------------------------------------------- inline + block conversion
    def conv(self, s):
        out = []
        i = 0
        n = len(s)
        while i < n:
            c = s[i]
            if c == '\\':
                m = re.match(r'\\([A-Za-z@]+\*?|.)', s[i:], re.S)
                if not m:
                    i += 1
                    continue
                name = m.group(1)
                i += len(m.group(0))
                if re.match(r'[A-Za-z@]', name):
                    i = skip_spaces_after_word(s, i)
                h, i = self.command(name, s, i)
                out.append(h)
            elif c == '{':
                g, i = read_group(s, i)
                out.append(self.conv(g))
            elif c == '}':
                i += 1
            elif c == '$':
                j = s.index('$', i + 1)
                out.append(self.math(s[i + 1:j]))
                i = j + 1
            elif c == '~':
                out.append('&nbsp;')
                i += 1
            elif s.startswith('---', i):
                out.append('—')
                i += 3
            elif s.startswith('--', i):
                out.append('–')
                i += 2
            elif s.startswith('``', i):
                out.append('“')
                i += 2
            elif s.startswith("''", i):
                out.append('”')
                i += 2
            elif c == '`':
                out.append('‘')
                i += 1
            elif c == "'":
                out.append('’')
                i += 1
            elif c in '<>&':
                out.append(html.escape(c))
                i += 1
            else:
                out.append(c)
                i += 1
        return ''.join(out)

    def inline(self, s):
        return paragraphs(self.conv(s), single_bare=True)

    def math(self, m):
        m = m.strip()
        for k in sorted(MATH, key=len, reverse=True):
            m = re.sub(re.escape(k) + r'(?![A-Za-z])', MATH[k], m)
        m = m.replace('{', '').replace('}', '').replace('\\', '').replace('-', '−')
        m = re.sub(r'\^(\S)', r'<sup>\1</sup>', m)
        m = re.sub(r'_(\S)', r'<sub>\1</sub>', m)
        return '<i>%s</i>' % m

    def command(self, name, s, i):
        f = self.f
        if name in SIMPLE:
            return SIMPLE[name], i
        if name in WORDS:
            return WORDS[name], i
        if ICONS.fullmatch(name):
            _, i = read_opt(s, i)
            return '', i
        if name in DROP_1ARG:
            _, i = read_opt(s, i)
            _, i = read_arg(s, i)
            return '', i
        if name == 'par':
            return '\n\n', i
        if name in ('emph', 'textit'):
            g, i = read_arg(s, i)
            return '<em>%s</em>' % self.conv(g), i
        if name == 'textbf':
            g, i = read_arg(s, i)
            return '<strong>%s</strong>' % self.conv(g), i
        if name in ('texttt', 'nolinkurl', 'url'):
            g, i = read_arg(s, i)
            return self.conv(g), i
        if name in ('textsc', 'textsuperscript', 'mbox', 'makebox', 'textls'):
            _, i = read_opt(s, i)
            _, i = read_opt(s, i)
            g, i = read_arg(s, i)
            inner = self.conv(g)
            return ('<sup>%s</sup>' % inner) if name == 'textsuperscript' else inner, i
        if name == 'textcolor':
            _, i = read_arg(s, i)
            g, i = read_arg(s, i)
            return self.conv(g), i
        if name == 'href':
            url, i = read_arg(s, i)
            text, i = read_arg(s, i)
            return a(url, self.conv(text)), i
        if name == 'hyperref':
            label, i = read_opt(s, i)
            text, i = read_arg(s, i)
            return a('#' + label.replace(':', '-'), self.conv(text)), i
        if name == 'string':
            g, i = read_arg(s, i)
            return html.escape(g), i
        if name == 'thecoursesite':
            return a(f.get('siteurl', ''), self.conv(f.get('sitename', 'Canvas'))), i
        for fld in ('coursenumber', 'coursetitle', 'term', 'discussion'):
            if name == 'the' + fld:
                return self.conv(f.get(fld, '')), i
        if name == 'finalexamschedule':
            opt, i = read_opt(s, i)
            return a('https://registrar.oregonstate.edu/exams/final-examination-schedule',
                     self.conv(opt or 'final exam schedule')), i
        if name == 'catalogdescription':
            g, i = read_arg(s, i)
            return (self.conv(g) + ' <span style="%s">(OSU Catalog)</span>\n\n' % S['small']), i
        if name in ('section', 'majorsection'):
            title, i = read_arg(s, i)
            slug = 'sec-support' if 'Support' in title else 'sec-' + re.sub(r'\W+', '-', title.lower()).strip('-')
            return block('<h2 id="%s" style="%s">%s</h2>' % (slug, S['h2'], self.conv(title))), i
        if name == 'subsection':
            _, i = read_opt(s, i)
            title, i = read_arg(s, i)
            return block('<h3 style="%s">%s</h3>' % (S['h3'], self.conv(title))), i
        if name == 'subsubsection':
            title, i = read_arg(s, i)
            return ('\n\n<strong style="font-family:%s">%s.</strong> ' % (SANS, self.conv(title))), i
        if name == 'begin':
            env, i = read_arg(s, i)
            body, i = find_env_end(s, i, env)
            return self.environment(env, body), i
        if name == 'makesyllabusheader':
            return block(self.header()), i
        if name == 'gradingsummary':
            note, i = read_opt(s, i)
            return block(self.grading(note)), i
        if name == 'REVLINE':
            return block('<p style="%s;text-align:right;margin-top:20px">rev. %s</p>'
                         % (S['small'], html.escape(self.revision()))), i
        if name == 'fillin':
            g, i = read_arg(s, i)
            return ('<span style="background-color:#FFF3B0;border:1px dashed #B08800;padding:0 4px;'
                    'border-radius:3px;color:#3D3200;">[INSTRUCTOR: %s]</span>' % self.conv(g)), i
        if name == 'syl@aipolicy':
            level, i = read_arg(s, i)
            title, i = read_arg(s, i)
            text, i = read_arg(s, i)
            return block(self.aibox(level, title, text)), i
        if name == 'abet':
            _, i = read_opt(s, i)
            _, i = read_arg(s, i)
            return '', i
        if name == 'examrow':
            return '', i
        self.warn('unknown command \\%s (arguments kept as text)' % name)
        return '', i

    def revision(self):
        r = self.f.get('revision', '')
        return datetime.date.today().isoformat() if r in ('', r'\revisiontoday') else r

    # -------------------------------------------------- environments
    def environment(self, env, body):
        if env in ('itemize', 'enumerate'):
            tag = 'ul' if env == 'itemize' else 'ol'
            _, j = read_opt(body, 0)
            items = split_items(body[j:])
            lis = ''.join('<li style="margin:0 0 4px 0">%s</li>' % paragraphs(self.conv(it), True)
                          for it in items)
            return block('<%s style="margin:4px 0 10px 0;padding-left:26px">%s</%s>' % (tag, lis, tag))
        if env == 'outcomes':
            return block(self.outcomes(body))
        if env == 'materials':
            return block(self.materials(body))
        if env == 'schedule':
            return block(self.schedule(body))
        if env == 'component':
            name, j = read_arg(body, 0)
            count, j = read_opt(body, j)
            weight, j = read_arg(body, j)
            head = ('<h3 style="%s;display:flex;justify-content:space-between">'
                    '<span>%s</span><span style="color:%s">%s&#8201;%%</span></h3>'
                    % (S['h3'], self.conv(name), ACCENT_DARK, html.escape(weight)))
            return block(head + paragraphs(self.conv(body[j:])))
        if env == 'bigquestions':
            return block('<p style="text-align:center;font-style:italic;font-size:19px;color:#444;'
                         'margin:12px 0">%s</p>' % self.inline(body))
        if env == 'graybox':
            _, j = read_opt(body, 0)
            title, j = read_arg(body, j)
            return block('<div style="%s"><p style="%s">%s</p>%s</div>'
                         % (S['panel'], S['boxtitle'], self.conv(title), paragraphs(self.conv(body[j:]))))
        if env == 'tcolorbox':
            _, j = read_opt(body, 0)
            return block('<div style="%s">%s</div>' % (S['panel'], paragraphs(self.conv(body[j:]))))
        if env in ('center', 'flushleft', 'minipage'):
            return self.conv(body)
        self.warn('unknown environment %s (content kept)' % env)
        return self.conv(body)

    def header(self):
        f = self.f
        c = self.conv
        top = c(f.get('campus', '')) + (' · ' + c(f['department']) if f.get('department') else '')
        out = ['<header>',
               '<p style="font-family:%s;font-size:13px;color:%s;text-transform:uppercase;margin:0;'
               'display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px">'
               '<span>%s</span><strong style="color:%s">%s</strong></p>'
               % (SANS, MUTED, top, ACCENT_DARK, c(f.get('term', ''))),
               '<h1 style="%s"><span style="color:%s">%s</span> %s</h1>'
               % (S['h1'], ACCENT, c(f.get('coursenumber', '')), c(f.get('coursetitle', '')))]
        if f.get('tagline'):
            out.append('<p style="font-variant:small-caps;letter-spacing:0.04em;font-size:20px;'
                       'color:#555;margin:0">%s</p>' % c(f['tagline']))
        out.append('<div style="border-top:2px solid %s;margin:4px 0 10px 0"></div>' % ACCENT)
        sec = c(f.get('sectionnumber', ''))
        if f.get('credits'):
            sec += ' · %s credits' % c(f['credits'])
        email = f.get('email', '')
        course = [('Section', sec), ('Meets', c(f.get('meetings', ''))), ('Where', c(f.get('location', ''))),
                  ('Prereqs', c(f.get('prerequisites', ''))),
                  ('Website', a(f.get('siteurl', ''), c(f.get('sitename', ''))))]
        name = c(f.get('instructor', '')) + (' (%s)' % c(f['pronouns']) if f.get('pronouns') else '')
        instr = [('Name', name), ('Office', c(f.get('office', ''))), ('Hours', c(f.get('officehours', ''))),
                 ('Email', a('mailto:' + email, html.escape(email)) if email else ''),
                 ('Questions', c(f.get('discussion', '')))]

        def card(title, rows):
            trs = ''.join('<tr><th scope="row" style="%s;padding:2px 10px 2px 0;width:6em">%s</th>'
                          '<td style="padding:2px 0">%s</td></tr>' % (S['th'], k, v)
                          for k, v in rows if v.strip())
            return ('<div style="flex:1 1 300px"><table style="border-collapse:collapse;font-size:15px">'
                    '<caption style="%s;text-align:left;font-weight:bold;padding-bottom:4px">%s</caption>%s'
                    '</table></div>' % (S['th'], title, trs))
        out.append('<div style="%s;display:flex;flex-wrap:wrap;gap:12px">%s%s</div>'
                   % (S['panel'], card('Course', course), card('Instructor', instr)))
        out.append('</header>')
        return '\n'.join(out)

    def outcomes(self, body):
        opt, j = read_opt(body, 0)
        items = split_items(body[j:])
        rows, bloom_any, abet_any = [], False, False
        for k, it in enumerate(items, 1):
            m = re.search(r'\\abet\s*(\[([^\]]*)\])?\s*\{([^}]*)\}', it)
            bloom = abet = ''
            if m:
                bloom, abet = (m.group(2) or ''), m.group(3)
                abet_any = True
                bloom_any = bloom_any or bool(bloom)
            rows.append((k, self.inline(it), bloom, abet))
        th = '<th scope="col" style="%s">%s</th>'
        head = th % (S['th'], 'LO') + th % (S['th'], 'Outcome')
        if bloom_any:
            head += th % (S['th'] + ';text-align:center', 'Bloom')
        if abet_any:
            head += th % (S['th'] + ';text-align:center', 'ABET')
        trs = ''
        for k, text, bloom, abet in rows:
            tr = ('<th scope="row" style="%s;color:%s;font-family:%s;font-weight:bold;white-space:nowrap">LO%d</th>'
                  '<td style="%s">%s</td>' % (S['td'], ACCENT_DARK, SANS, k, S['td'], text))
            if bloom_any:
                tr += '<td style="%s;text-align:center;color:%s">%s</td>' % (S['td'], MUTED, bloom)
            if abet_any:
                tr += '<td style="%s;text-align:center;color:%s;white-space:nowrap">%s</td>' % (S['td'], MUTED, abet)
            trs += '<tr>%s</tr>' % tr
        key = ''
        if abet_any:
            key = '<p style="%s;margin:6px 0 0 0">%s</p>' % (S['small'], self.conv(macro_body(self.cls, 'abetkey')))
        intro = ('<p style="%s">%s</p>' % (S['p'], self.inline(opt))) if opt else ''
        return ('<section style="%s"><h2 id="sec-learning-outcomes" style="font-family:%s;font-size:22px;'
                'color:%s;margin:0 0 6px 0">Learning Outcomes</h2>%s<table style="%s"><thead><tr>%s</tr>'
                '</thead><tbody>%s</tbody></table>%s</section>'
                % (S['outcomes'], SANS, ACCENT_DARK, intro, S['table'], head, trs, key))

    def materials(self, body):
        badge = {'required': ('Required', 'background:%s;color:#fff;border:1px solid %s' % (ACCENT, ACCENT)),
                 'recommended': ('Recommended', 'background:#FBE9E2;color:%s;border:1px solid %s' % (ACCENT_DARK, ACCENT)),
                 'optional': ('Optional', 'background:#fff;color:%s;border:1px solid %s' % (MUTED, MUTED)),
                 'technology': ('Technology', 'background:#555;color:#fff;border:1px solid #555')}
        parts = re.split(r'\\(required|recommended|optional|technology)\b', body)
        lis = ''
        for kind, text in zip(parts[1::2], parts[2::2]):
            label, style = badge[kind]
            lis += ('<li style="margin:0 0 8px 0;display:flex;gap:10px;align-items:baseline">'
                    '<span style="%s;font-family:%s;font-size:11px;font-weight:bold;text-transform:uppercase;'
                    'border-radius:3px;padding:1px 4px;min-width:8.5em;text-align:center;flex:none">%s</span>'
                    '<span>%s</span></li>' % (style, SANS, label, self.inline(text)))
        return '<ul style="list-style:none;padding:0;margin:6px 0 12px 0">%s</ul>' % lis

    def grading(self, note):
        th = '<th scope="col" style="%s;%s">%s</th>'
        rows = ''
        total = 0.0
        for k, (name, count, weight) in enumerate(self.components):
            bg = 'background:%s;' % PANEL if k % 2 else ''
            total += float(weight)
            rows += ('<tr style="%s"><td style="%s">%s</td><td style="%s;text-align:center">%s</td>'
                     '<td style="%s;text-align:right">%s&#8201;%%</td></tr>'
                     % (bg, S['td'], self.conv(name), S['td'], self.conv(count) or '–', S['td'], weight))
        tot = ('%g' % total)
        if abs(total - 100) > 1e-9:
            self.warn('grading weights add up to %s%%' % tot)
        comp = ('<table style="%s"><caption style="%s;text-align:left;font-weight:bold;color:%s;'
                'text-transform:none;font-size:16px">Graded Components</caption><thead><tr>%s%s%s</tr></thead>'
                '<tbody>%s</tbody><tfoot><tr style="border-top:1px solid %s"><th scope="row" style="%s;'
                'text-align:left">Total</th><td></td><td style="%s;text-align:right"><strong>%s&#8201;%%'
                '</strong></td></tr></tfoot></table>'
                % (S['table'], S['th'], ACCENT_DARK, th % (S['th'], '', 'Component'),
                   th % (S['th'], 'text-align:center', 'Count'), th % (S['th'], 'text-align:right', 'Weight'),
                   rows, LINE, S['td'], S['td'], tot))
        scale_src = macro_body(self.cls, 'gradingscale')
        cells = []
        for line in scale_src.split(r'\\'):
            p = [self.conv(x).strip() for x in line.split('&')]
            if len(p) == 4:
                cells += [(p[0], p[1]), (p[2], p[3])]
        cells.sort(key=lambda sc: -int(re.match(r'\d+', sc[0]).group(0)))
        scale_rows = ''.join('<tr><td style="%s">%s</td><td style="%s">%s</td></tr>' % (S['td'], sc, S['td'], g)
                             for sc, g in cells)
        scale = ('<table style="%s;width:auto"><caption style="%s;text-align:left;font-weight:bold;color:%s;'
                 'text-transform:none;font-size:16px">Grading Scale</caption><thead><tr>%s%s</tr></thead>'
                 '<tbody>%s</tbody></table><p style="%s">Scores are percentages of the weighted course total, rounded to the nearest whole number (89.50 becomes 90).</p>'
                 % (S['table'], S['th'], ACCENT_DARK, th % (S['th'], '', 'Score'), th % (S['th'], '', 'Grade'),
                    scale_rows, S['small']))
        notehtml = ('<p style="%s">%s</p>' % (S['small'], self.inline(note))) if note else ''
        return ('<div style="display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start">'
                '<div style="flex:3 1 320px">%s%s</div><div style="flex:2 1 200px">%s</div></div>'
                % (comp, notehtml, scale))

    def schedule(self, body):
        note, j = read_opt(body, 0)
        _, j = read_arg(body, j)          # tabularray colspec: not needed in HTML
        rows = [r for r in re.split(r'\\\\', body[j:]) if r.strip()]
        term = self.calendar.get(self.f.get('term', '').strip())
        if term:
            start, hols = term
            week1 = start + datetime.timedelta(days=(7 - start.weekday()) % 7)
            holdays = set()
            for d1, d2, _ in hols:
                d = d1
                while d <= d2:
                    holdays.add(d)
                    d += datetime.timedelta(days=1)
        out = '<table style="%s;border:1px solid %s"><thead><tr style="background:%s">' % (S['table'], ACCENT, ACCENT)
        head = [self.inline(x) for x in rows[0].split('&')]
        out += ''.join('<th scope="col" style="%s;color:#fff">%s</th>' % (S['th'], h) for h in head)
        out += '</tr></thead><tbody>'
        for k, r in enumerate(rows[1:]):
            exam = r'\examrow' in r
            cells = [self.inline(x) for x in r.replace(r'\examrow', '').split('&')]
            style = 'background:#FBE9E2;font-weight:bold;' if exam else ('background:%s;' % PANEL if k % 2 else '')
            wk = cells[0]
            if term and re.fullmatch(r'\d+', wk):
                n = int(wk)
                monday = week1 + datetime.timedelta(weeks=n - 1) if n else week1 - datetime.timedelta(weeks=1)
                shown = start if n == 0 else monday
                hit = any(monday + datetime.timedelta(days=d) in holdays for d in range(5))
                wk = ('%s <span style="font-size:13px;font-weight:normal;color:%s;white-space:nowrap">%s%s</span>'
                      % (n, ACCENT_DARK if hit else MUTED, fmt_day(shown), '†' if hit else ''))
            out += '<tr style="%s"><th scope="row" style="%s;text-align:left;font-weight:inherit;white-space:nowrap">%s</th>' % (style, S['td'], wk)
            out += ''.join('<td style="%s">%s</td>' % (S['td'], c) for c in cells[1:]) + '</tr>'
        out += '</tbody></table>'
        if term:
            txt = ''
            if start != week1:
                txt += 'Classes begin %s, %s (week 0). ' % (start.strftime('%a'), fmt_day(start))
            txt += 'Dates are the Monday of each week; week 11 is finals week.'
            if hols:
                items = []
                for d1, d2, hname in hols:
                    span = '%s, %s' % (d1.strftime('%a'), fmt_day(d1))
                    if d2 != d1:
                        span += '–%s, %s' % (d2.strftime('%a'), fmt_day(d2))
                    items.append('%s (%s)' % (span, self.inline(hname)))
                txt += ' <span style="color:%s">†</span> No classes: %s.' % (ACCENT_DARK, '; '.join(items))
            out += '<p style="%s">%s</p>' % (S['small'], txt)
        if note:
            out += '<p style="%s;font-style:italic">%s</p>' % (S['small'], self.inline(note))
        return out

    def aibox(self, level, title, text):
        icon = {'none': ('⊘', '#A4262C'), 'minor': ('◔', ACCENT), 'assignment': ('◑', ACCENT),
                'encouraged': ('●', ACCENT), 'custom': ('!', ACCENT)}.get(self.conv(level), ('', ACCENT))
        return ('<div style="%s;display:flex;gap:12px;align-items:flex-start;margin-bottom:16px">'
                '<span aria-hidden="true" style="font-size:30px;line-height:1;color:%s;flex:none;width:36px;'
                'text-align:center;font-family:%s">%s</span><div><p style="%s">%s</p>%s</div></div>'
                % (S['panel'], icon[1], SANS, icon[0], S['boxtitle'], self.conv(title), paragraphs(self.conv(text))))

    # -------------------------------------------------- whole page
    def render(self):
        text = self.expand_shared(self.body)
        main = paragraphs(self.conv(text))
        f = self.f
        title = html.unescape(re.sub('<[^>]+>', '', '%s %s Syllabus (%s)' % (
            self.conv(f.get('coursenumber', '')), self.conv(f.get('coursetitle', '')), self.conv(f.get('term', '')))))
        return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                '<title>%s</title>\n</head>\n<body style="margin:0;background:#fff">\n'
                '<!-- Canvas: paste everything between the CANVAS markers into the page\'s HTML editor. -->\n'
                '<!-- CANVAS START -->\n<div style="%s">\n<main>\n%s\n</main>\n</div>\n<!-- CANVAS END -->\n'
                '</body>\n</html>\n' % (html.escape(title), S['body'], main))


def skip_spaces_after_word(s, i):
    """TeX ignores spaces after a control word (but keep a paragraph break)."""
    j = i
    while j < len(s) and s[j] in ' \t':
        j += 1
    if j < len(s) and s[j] == '\n':
        k = j + 1
        while k < len(s) and s[k] in ' \t':
            k += 1
        if k < len(s) and s[k] == '\n':
            return j            # blank line follows: keep it
        return k
    return j


def split_items(body):
    """Split a list body on top-level \\item."""
    items, depth, cur, i = [], 0, None, 0
    while i < len(body):
        if body.startswith(r'\begin{', i):
            depth += 1
        elif body.startswith(r'\end{', i):
            depth -= 1
        if depth == 0 and body.startswith(r'\item', i) and not re.match(r'[A-Za-z]', body[i + 5:i + 6]):
            if cur is not None:
                items.append(cur)
            cur = ''
            i += 5
            continue
        if cur is not None:
            cur += body[i]
        i += 1
    if cur is not None:
        items.append(cur)
    return items


def resolve_ifs(s, conds):
    """Evaluate the known TeX conditionals (\\ifX ... \\else ... \\fi), innermost first."""
    toks = sorted(conds, key=len, reverse=True)
    pat = re.compile('|'.join(re.escape(t) for t in toks) + r'|\\else\b|\\fi\b')
    stack, out_stack = [], ['']
    pos = 0
    for m in pat.finditer(s):
        out_stack[-1] += s[pos:m.start()]
        pos = m.end()
        t = m.group(0)
        if t in conds:
            stack.append([conds[t], False])   # value, in-else
            out_stack.append('')
        elif t == r'\else':
            stack[-1][1] = True
            out_stack[-1] = [out_stack[-1]]
            out_stack.append('')
        else:  # \fi
            val, in_else = stack.pop()
            if in_else:
                else_part = out_stack.pop()
                then_part = out_stack.pop()[0]
            else:
                then_part, else_part = out_stack.pop(), ''
            out_stack[-1] += then_part if val else else_part
    out_stack[-1] += s[pos:]
    return out_stack[0]


def main(argv):
    """tohtml.py [--out DIR] [course ...]; a course is a name here (cs434) or a path to any .tex file."""
    out_dir = os.path.join(HERE, 'html')
    if '--out' in argv:
        i = argv.index('--out')
        out_dir = os.path.abspath(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    os.makedirs(out_dir, exist_ok=True)
    status = 0
    for p in argv or sorted(x for x in os.listdir(HERE) if re.fullmatch(r'cs\d+\.tex|generic\.tex', x)):
        p = p if p.endswith('.tex') else p + '.tex'
        syl = Syllabus(os.path.abspath(p) if os.path.exists(p) else os.path.join(HERE, p))
        try:
            page = syl.render()
        except Exception as e:  # report and keep going
            print('%-10s HTML FAILED: %s' % (syl.name, e))
            status = 1
            continue
        out = os.path.join(out_dir, syl.name + '.html')
        with open(out, 'w') as fh:
            fh.write(page)
        print('%-10s html ok%s' % (syl.name, ''.join('\n           ! ' + w for w in syl.warnings)))
    return status


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
