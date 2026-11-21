#!/usr/bin/env python3
"""check.py -- catch stale or missing course facts before a syllabus goes out.

    python3 check.py [cs434 ...]      (run by ./build.sh after building)

Warns when a course file
  - still links the generic Canvas address instead of its own course page,
  - names a term that calendar.tex does not list (so the schedule has no dates),
  - names a term that has already ended,
  - has an empty required field (meetings, location, credits, ...),
  - has a revision date older than the start of its term's previous term (likely not updated),
and when a built PDF is not the usual page count.
Exit status is 0 even with warnings; they are advice, not errors.
"""
import datetime
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tohtml import HERE, fields, load_calendar, strip_comments  # noqa: E402

EXPECTED_PAGES = 6
GENERIC_SITES = {'https://canvas.oregonstate.edu', 'https://canvas.oregonstate.edu/'}
REQUIRED = ['coursenumber', 'coursetitle', 'term', 'sectionnumber', 'credits', 'meetings', 'location']


def pdf_pages(path):
    try:
        out = subprocess.run(['pdfinfo', path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             universal_newlines=True).stdout
        m = re.search(r'Pages:\s+(\d+)', out)
        return int(m.group(1)) if m else None
    except OSError:
        return None


def check(name, calendar, today):
    src = strip_comments(open(os.path.join(HERE, name + '.tex')).read())
    pre = src.split(r'\begin{document}', 1)[0]
    f = fields(pre)
    w = []
    for k in REQUIRED:
        if not f.get(k, '').strip():
            w.append('\\%s is empty' % k)
    if f.get('siteurl', 'https://canvas.oregonstate.edu').strip() in GENERIC_SITES:
        w.append('\\coursesite still points to the generic Canvas address; paste this offering\'s course URL')
    term = f.get('term', '').strip()
    if term not in calendar:
        w.append('term "%s" is not in calendar.tex, so the schedule has no dates' % term)
    else:
        start, _ = calendar[term]
        week1 = start + datetime.timedelta(days=(7 - start.weekday()) % 7)
        end = week1 + datetime.timedelta(weeks=10, days=4)       # Friday of finals week
        if end < today:
            w.append('term %s ended %s; update \\term, \\meetings, \\location, and the schedule' % (term, end))
        rev = f.get('revision', '').strip()
        if re.fullmatch(r'\d{4}-\d\d-\d\d', rev):
            r = datetime.date(*map(int, rev.split('-')))
            if r < start - datetime.timedelta(days=150):
                w.append('revision date %s is long before the term starts (%s)' % (rev, start))
    pdf = os.path.join(HERE, 'pdf', name + '.pdf')
    if os.path.exists(pdf):
        n = pdf_pages(pdf)
        if n is not None and n != EXPECTED_PAGES:
            w.append('PDF has %d pages (expected %d)' % (n, EXPECTED_PAGES))
    if 'Course Title' in f.get('coursetitle', '') or 'CS 000' in f.get('coursenumber', ''):
        w.append('still has template placeholder text')
    return w


def main(argv):
    names = [n[:-4] if n.endswith('.tex') else n for n in argv] or sorted(
        x[:-4] for x in os.listdir(HERE) if re.fullmatch(r'cs\d+\.tex', x))
    calendar = load_calendar()
    today = datetime.date.today()
    total = 0
    for n in names:
        if not re.fullmatch(r'cs\d+', n):
            continue
        w = check(n, calendar, today)
        total += len(w)
        for msg in w:
            print('%-10s check: %s' % (n, msg))
    if total == 0:
        print('checks     all clear')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
