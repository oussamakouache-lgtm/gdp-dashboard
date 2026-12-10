#!/usr/bin/env python3
"""Check a script before sending it to ElevenLabs (Modern Standard Arabic, pan-Arab).
Usage: python3 msa_check.py script.txt
Flags dialect words (with the MSA replacement), digits, Latin letters and very long sentences,
and prints the length estimate (~8–11 letters/s; the James voice read 899 letters in 111 s)."""
import re, sys
DIALECT = {
 'هالسنة':'هذه السنة','هالشهر':'هذا الشهر','هاد':'هذا','هذي':'هذه','هيك':'هكذا','كذا':'هكذا',
 'شوف':'انظر','تشوف':'ترى','مو':'ليس','مش':'ليس','ماشي':'ليس','ليش':'لماذا','ليه':'لماذا','علاش':'لماذا',
 'اللي':'الذي/التي','بس':'لكن/فقط','زي':'مثل','كيف':'(تحقق: كيف/مثل)','وش':'ماذا','إيش':'ماذا','ايش':'ماذا',
 'شنو':'ماذا','واش':'هل','بزاف':'كثيرًا','برشا':'كثيرًا','كتير':'كثيرًا','وايد':'كثيرًا','دحين':'الآن',
 'الحين':'الآن','دلوقتي':'الآن','هلق':'الآن','توا':'الآن','حاجة':'شيء','حاجه':'شيء','عشان':'لأن/من أجل',
 'علشان':'لأن/من أجل','باش':'لكي','ياخي':'يا أخي','يعني':'(مقبول باعتدال) أي','خلاص':'انتهى','برضو':'أيضًا',
 'كمان':'أيضًا','زاد':'زاد','راح':'ذهب/سوف','رح':'سوف','حيكون':'سيكون','بدك':'تريد','تبي':'تريد','عايز':'تريد',
 'نتا':'أنت','انتا':'أنت','إنتا':'أنت','فلوس':'المال','مصاري':'المال','دراهم':'المال (إن لم تكن عملة)',
}
t = open(sys.argv[1], encoding='utf-8').read()
bad = 0
for i, line in enumerate(t.splitlines(), 1):
    for w in re.findall(r'[ء-يً-ْ]+', line):
        b = re.sub(r'[ً-ْ]', '', w)
        for cand in (b, re.sub(r'^(و|ف)', '', b)):
            if cand in DIALECT and DIALECT[cand] != cand:
                print(f'line {i}: dialect «{w}» → {DIALECT[cand]}'); bad += 1; break
    if re.search(r'[0-9٠-٩]', line):
        print(f'line {i}: digits → write numbers in words (ثلاثة وتسعون ألفًا) unless shown on screen only'); bad += 1
    if re.search(r'[A-Za-z]{2,}', re.sub(r'\[[^\]]*\]', '', line)):
        print(f'line {i}: Latin letters → write the word in Arabic letters'); bad += 1
    for s in re.split(r'[.؟?!…]+', line):
        if len(s.split()) > 22: print(f'line {i}: sentence of {len(s.split())} words → split it (max ~20)'); bad += 1
letters = len(re.sub(r'[^ء-ي]', '', re.sub(r'\[[^\]]*\]', '', t)))
print(f'letters {letters} ≈ {letters/11:.0f}–{letters/8:.0f} s of speech; issues: {bad}')
