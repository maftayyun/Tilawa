"""P4 (batch 2): the lesson map of the whole book, for the author's approval, as a PDF she can fill in.

usage: NODE_PATH=$(npm root -g) node site3/lesson_map_shots.js https://maftayyun.github.io/Tilawa/ <shots dir>
       python3 -I site3/lesson_map.py <dir with the built lesson.html and lesson-p3.html> <out dir> <book dir> <shots dir>
       (the book dir needs course.json, clip-check.txt, sunniya_reader_list.csv and quran.json; pip install pymupdf pillow)

Since 6 Dec (Dr. Ayman: «Add ayahs and who read it and all a screen shot of each», «Spilt it», «Leave a place for
comment for every point», «Add your opinion and recommendation»): ten files, see FILES and the second half of this file.

One PDF for the whole book, so the author reviews it once (Dr. Ayman, 5 Dec): one cover, the key-terms page, then one part
per chapter in the book's order (ORDER, as on the index). Each part opens with a page for the chapter, then one page per
lesson: one lesson per section of the book (L3-A1/A2 and L3-B1/B2 are one section each: the book splits them only into two
tables). Dr. Ayman, 6 Dec: «Lesson plan - all lessons», «For review».

Every lesson page has: its title in her terms (her section heading, as on the site), her rule word for word (the section's
quote chosen by hand: book_chapters.RULES for the six chapters built from the book, HAND below for the three built by hand),
the cards it uses with their codes, the steps (which are on the site today and which are proposals), «رأينا ومقترحنا»,
options to tick, a field for another title and a field for her notes.
  - Steps follow P3's shape («خمّن أولًا»، «مثال محلول»، «انظر هنا»، «وحدك») where the section has a clear verdict (VERDICT);
    elsewhere they use the questions the live chapter already asks: «وصلت أم وقفت؟»، «أيّها قرأت؟»، the time in beads.
  - MD-H and L6-I have no usable example: their pages say so and propose no steps.
  - التفخيم keeps its twelve lessons as written on 5 Dec (TAFKHIM), with a line added on what is on the site today.

Writes:
  - site3/lesson_map.json: the map by reference only (section ids, the codes each lesson uses, the rule's source, the steps
    by kind). No book text, so it can live on the code branch.
  - the PDF (book text inside, so it stays off the code branch). Chromium prints it (node Playwright), PyMuPDF adds the form
    fields (pip install pymupdf). The build stops if a page overflows, or if any field cannot be filled in and read back.
Dr. Ayman, 5 Dec: «اعمل بي دي أف وفيه مكان للتعديل مع رأيك ومقترحك وخيارات».
"""
import json, os, re, subprocess, sys

import pymupdf

ORDER = ['haraka', 'sakin', 'tafkhim', 'shadda', 'muarra', 'tanwin', 'madd', 'waqf', 'ibtida']   # build.ORDER, the book's order
MERGE = {'L3-A1': 'L3-A', 'L3-A2': 'L3-A', 'L3-B1': 'L3-B', 'L3-B2': 'L3-B'}

# التفخيم, as written on 5 Dec (one lesson per section; Claude's opinion and the options, our own words in her terms)
TAFKHIM = [
    ('TR-A', 'هذا القسم أطول أقسام الباب: ١٩ مثالًا لأربعة حروف. نقترح أن يبقى درسًا واحدًا لأن القاعدة واحدة للحروف الأربعة.',
     ['يبقى درسًا واحدًا', 'يُقسم درسين: (ص، ض) ثم (ط، ظ)']),
    ('TR-B', 'نقترح درسًا مستقلًّا لحالات التفخيم الأربع في (ق، غ، خ).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي «تفخيم نسبي»']),
    ('TR-C', 'درس قصير بالمثال المحلول وحده، بلا أسئلة، لأن الكتاب لا يسأل عن «تفخيم نسبي» حكمًا ثالثًا (قرار د. أيمن).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-D', 'نقترح درسًا مستقلًّا: (ر) تُفخّم وصلًا بالفتحة والضمة، وفوقها سكون بعد مفتوح أو مضموم أو همزة الوصل.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (رۡ قبل ص، ط، ق)']),
    ('TR-E', 'قاعدة قصيرة بأربعة أمثلة. نقترح أن تبقى درسًا مستقلًّا لأن شرطها (اتصال ص، ط، ق) يختلف عن الدرس السابق.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-F', 'نقترح درسًا مستقلًّا للوقف على (ر) بالتسكين بعد مفتوح أو مضموم أو ألف أو واو.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع درس «ر: تُفخّم»']),
    ('TR-G', 'نقترح درسًا مستقلًّا لترقيق (ر). فيه ثلاثة أمثلة مسجّلة فقط، فيتكرّر مثال «خمّن» في سؤال «وحدك».',
     ['يبقى درسًا مستقلًّا', 'تُضاف أمثلة من الكتاب لها تسجيل']),
    ('TR-H', 'ثلاثة أمثلة: الحكم فيها بحركة الحرف قبل الساكن. نقترح أن يبقى درسًا مستقلًّا قبل حالات رواية حفص.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (حالات رواية حفص)']),
    ('TR-I', 'ثمانية أمثلة مختلفة الحكم. مثال «فِرۡقٖ» (تفخم أو ترقق) لا يدخل الأسئلة لأن حكمه ليس واحدًا.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: ما يُفخّم، ثم ما يُرقّق']),
    ('TR-J', 'نقترح درسًا مستقلًّا للام في لفظ الجلالة: تُفخّم في خمس حالات وتُرقّق في حالتين.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: التفخيم، ثم الترقيق']),
    ('TR-K', 'نقترح درسًا مستقلًّا. ويمكن أن يأتي بعد الدرس الأول (ص، ض، ط، ظ) ليقابل ما يُفخّم دائمًا بما يُرقّق دائمًا.',
     ['يبقى في مكانه', 'يُنقل بعد الدرس الأول']),
    ('TR-L', 'هذه القاعدة عن الرسم لا عن التفخيم، فليس فيها سؤال «تُفخّم أم تُرقّق؟». نقترح أن تبقى آخر الباب.',
     ['تبقى آخر الباب', 'تُنقل إلى باب آخر: ____']),
]
LESSONS = TAFKHIM   # the name the 5 Dec map used
ROLE = {'guess': 'خمّن أولًا، ثم المثال المحلول', 'look': 'انظر هنا (الحرف أحمر)', 'alone': 'وحدك (كما في المصحف)'}

# her rule for the three chapters built by hand (no RULES entry): paragraphs of course.json's section `rule`, chosen by
# hand (her heading lines and the neighbouring section's prose left out), each checked against its first words
HAND = {
    'L2-A': [('L2-A', 2, 'رسمًا: هي كل حرف'), ('L2-A', 3, '-وصلًا؛ يلفظ'), ('L2-A', 4, '-وقفًا؛ تُلفظ')],
    'L3-A': [('L3-A1', 2, 'رسمًا: الحروف التي'), ('L3-A1', 6, 'الحروف السّاكنة المهتزّة')],
    'L3-B': [('L3-B1', 0, 'الحروف السّاكنة الثابتة')],
    'WS-A': [('WS-A', 0, 'الوقف: هو إحدى')],
    'WS-B': [('WS-B', 4, 'السّكت: هو'), ('WS-B', 5, 'رسمًا'), ('WS-B', 6, '-وصلًا؛'), ('WS-B', 7, 'وقفًا؛')],
}

# sections with a clear verdict, asked the P3 way: (the question, the verdict her rule gives for the section)
VERDICT = {
    'L3-A': ('قِف عليها: يهتزّ الحرف أم يثبت؟', 'يهتزّ'),
    'L3-B': ('قِف عليها: يهتزّ الحرف أم يثبت؟', 'يثبت'),
    'L4-A': ('وصلًا: تُلفظ المعرّاة أم لا تُلفظ؟', 'لا تُلفظ'),
    'L4-B': ('وصلًا: تُلفظ المعرّاة أم لا تُلفظ؟', 'لا تُلفظ'),
    'L4-C': ('وصلًا: تُلفظ المعرّاة أم لا تُلفظ؟', 'تُلفظ'),
    'L4-D': ('وصلًا: تُلفظ المعرّاة أم لا تُلفظ؟', 'تُلفظ'),
    'L4-E': ('تُلفظ المعرّاة أم لا تُلفظ؟', 'تُلفظ'),
    'MD-E': ('وصلًا: يُلفظ الصوت المدّي أم لا يُلفظ؟', 'لا يُلفظ'),
    'MD-F': ('يُلفظ الصوت المدّي أم لا يُلفظ؟', 'لا يُلفظ'),
    'MD-G': ('وصلًا: تُلفظ الألف أم لا تُلفظ؟', 'لا تُلفظ'),
    'L6-G': ('ابدأ: بحرف الهمزة + كسرة، أم بحرف الهمزة + ضمة؟', 'بحرف الهمزة + كسرة'),
    'L6-H': ('ابدأ: بحرف الهمزة + كسرة، أم بحرف الهمزة + ضمة؟', 'بحرف الهمزة + ضمة'),
}
# «انظر هنا» with one example of each verdict: the other one from this earlier lesson
MIX = {'L3-B': 'L3-A', 'L4-C': 'L4-A', 'L6-H': 'L6-G'}
# the time her rule gives the whole section, for «كم زمن لفظ الأحمر؟» on cards whose caption does not state it
TIME_RULE = {'MD-A': 'حركتان', 'MD-I': '4 حركات', 'MD-K': '6 حركات', 'MD-L': '6 حركات'}
# sections whose quoted rule is only a heading: her conditions are a column of her table (course.json tables), quoted too
COND = {'TR-D', 'TR-G'}
# a card our view must flag by hand (Dr. Ayman, 6 Dec: the book row's number does not match the clip's ayah)
CARD_NOTE = {'MD-C-02': 'رقم الآية «١٥» في صفّ الكتاب لا يوافق آية التسجيل (سورة الأنعام، الآية 25). حُذف الرقم من البطاقة على الموقع (قرار د. أيمن، 6 ديسمبر). نرجو أن تخبرينا: أيّ الموضعين أردتِ؟'}
# no usable example: no steps are proposed, and the page says why
NONE = {
    'MD-H': 'لا مثال صالح للخطوات: الكلمة واحدة في رواية حفص كما تقول القاعدة، وعلى الموقع بطاقتها وحدها بصوت المنشاوي (MN-MD-H-01-W). فلا «خمّن» ولا «انظر هنا» ولا «وحدك».',
    'L6-I': 'لا مثال صالح للخطوات: تسجيلا «ابدأ» للمثالين (L6-I-01-B، L6-I-02-B) لم يجتازا فحص الكلام (سُمع فيهما غير الكلمة)، فليس على الموقع إلا «صِل». ودرس الابتداء لا يقوم بلا تسجيل «ابدأ».',
}

# the other chapters, one lesson per section: Claude's opinion and the options (our own words, in her terms)
OTHER = {
    'L2-A': ('الباب قاعدة واحدة بحالتين (وصلًا، وقفًا)، فنقترح أن يبقى درسًا واحدًا. على الموقع اليوم سطر «رسمًا» وحده من القاعدة؛ ونقترح أن تظهر معه فقرتا «وصلًا» و«وقفًا» بنصّهما (من بنود المراجعة الثالثة المفتوحة).',
             ['يبقى درسًا واحدًا', 'يُقسم درسين: وصلًا، ثم وقفًا']),
    'L3-A': ('نقترح أن يصير الباب درسين: المهتزّة ثم الثابتة. سؤال «يهتزّ أم يثبت؟» موجود اليوم في آخر الباب للنوعين معًا؛ وفي الدرسين يأتي على أمثلة كل درس.',
             ['درس مستقل للمهتزّة', 'يبقى الباب درسًا واحدًا كما هو اليوم']),
    'L3-B': ('في الدرس الثاني يأتي «انظر هنا» بمثال يثبت ومثال يهتزّ من الدرس الأول، فيقارن المتعلّم بين النوعين.',
             ['درس مستقل للثابتة', 'يُدمج مع الدرس السابق']),
    'L3-C': ('نقترح درسًا مستقلًّا: الحرف المشدّد حرفان، الأول ساكن والثاني متحرك. سؤال «أيّها قرأت؟» على أمثلته موجود اليوم في آخر الباب؛ ونقترح أن يأتي بعد أمثلته مباشرة.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس (نّ، مّ)']),
    'L3-D': ('نقترح درسًا مستقلًّا لأن زمن الحرف الأول هنا حركتان، لا «حركة + بعض حركة». فيه ١١ مثالًا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-A': ('أكبر أقسام الباب (١٦ مثالًا). نقترح درسًا مستقلًّا، و«وقفًا» (تُلفظ بالتّسكين) يأتي في المثال المحلول نفسه.',
             ['يبقى درسًا واحدًا', 'يُقسم: وصلًا، ثم وقفًا']),
    'L4-B': ('استثناء الحالة الأولى. نقترح درسًا قصيرًا بعدها مباشرة: الحكم واحد (لا تُلفظ)، والفرق في لفظ الواو والياء.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-C': ('هنا يتغيّر الحكم: تُلفظ ن المعرّاة بزمن حركتين. نقترح أن يأتي «انظر هنا» بمثال من هذا الدرس ومثال من الحالة الأولى، ليقارن المتعلّم.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الميم المعرّاة']),
    'L4-D': ('ثلاثة أمثلة فقط. نقترح أن يبقى درسًا قصيرًا، أو يُدمج مع درس النون المعرّاة لأن الزمن واحد (حركتان).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-E': ('أربعة أمثلة في الكتاب، اثنان منها مسجّلان: تُلفظ طـ بالتّسكين دون اهتزاز. نقترح درسًا قصيرًا آخر الباب.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس آخر: ____']),
    'L5-A': ('أول دروس الباب، وفيه تعريف التنوين المتتابع «رسمًا». نقترح أن يبقى التعريف في رأس هذا الدرس، ثم أمثلته.',
             ['يبقى درسًا مستقلًّا', 'يُفصل التعريف في درس قصير قبله']),
    'L5-B': ('نقترح درسًا مستقلًّا: الواو والياء بعد التنوين المتتابع.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L5-C': ('نقترح درسًا مستقلًّا: يليه متحرك دون تشديد، وزمن ن التنوين حركتان.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L5-D': ('نقترح درسًا مستقلًّا للتنوين مع (م) يليه البا، وفيه تعريفه «رسمًا».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس آخر: ____']),
    'L5-E': ('أول درسي التنوين المتراكب، وفيه تعريفه «رسمًا». نقترح أن يبقى درسًا مستقلًّا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي']),
    'L5-F': ('نقترح درسًا مستقلًّا: يليه همزة الوصل، فتُلفظ ن التنوين بالكسرة وصلًا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-A': ('أول دروس الباب: الأصوات المدّيّة الخالية من الإشارات بزمن حركتين. السؤال المناسب هنا «كم زمن لفظ الأحمر؟» بالخرز. تعليق بطاقاته اليوم لا يذكر الزمن، فلا تدخل «مراجعة اليوم»؛ ونقترح أن يُؤخذ الجواب من قاعدتك.',
             ['يبقى درسًا مستقلًّا', 'يُقسم: وصلًا، ثم وقفًا']),
    'MD-B': ('مثالان. نقترح أن تأتي الصلة الكبرى بعده مباشرة، كما طلبتِ في المراجعة الثالثة، ويبقيا درسين.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (الصلة الكبرى)']),
    'MD-J': ('مثالان، بعد الصلة الصغرى كما طلبتِ. الفرق بينهما في الزمن (حركتان، ٤ حركات)، فنقترح سؤال الزمن بالخرز.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-C': ('الحكم هنا للوقف: ٢ أو ٤ أو ٦ حركات جوازًا، فلا جواب واحد لسؤال الزمن على «قِف». نقترح سؤال الزمن على «صِل» وحده (حركتان)، و«أيّها قرأت؟».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (واو أو يا ساكنتان)']),
    'MD-D': ('مثل الدرس السابق: الوقف ٢ أو ٤ أو ٦ حركات جوازًا، فسؤال الزمن على «صِل» وحده. نقترح أن يُدمجا، أو يبقيا متتاليين.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-E': ('الحكم واضح: لا تُلفظ وصلًا بهمزة الوصل، وتُلفظ وقفًا بزمن حركتين. نقترح خطوات «خمّن أولًا» و«انظر هنا» على الوصل.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الصفر المستدير']),
    'MD-F': ('ثمانية أمثلة في الكتاب، ستة منها مسجّلة، والحكم واحد: لا تُلفظ وصلًا أو وقفًا. نقترح درسًا مستقلًّا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الصفر المستطيل']),
    'MD-G': ('مثالان: لا تُلفظ الألف وصلًا، وتُلفظ وقفًا بزمن حركتين. لقلّة الأمثلة يتكرّر مثال «خمّن» في «وحدك».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-H': ('نقترح أن تبقى بطاقة واحدة بلا أسئلة، أو تُضمّ إلى درس قريب.',
             ['تبقى بطاقة في درس الصفر المستطيل', 'تبقى درسًا مستقلًّا من بطاقة واحدة']),
    'MD-I': ('أربع حركات، في ثمانية أمثلة من حالات مختلفة. نقترح سؤال «كم زمن لفظ الأحمر؟» بالخرز في الدرس.',
             ['يبقى درسًا واحدًا', 'يُقسم حسب الحالات']),
    'MD-K': ('ست حركات وسط الكلمة. نقترح سؤال الزمن ليفرّق المتعلّم بينه وبين الدرس السابق (٤ حركات).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-L': ('ست حركات. ثلاثة أمثلة في الكتاب، اثنان منها مسجّلان بصوت المنشاوي. وفي المراجعة الثالثة بند مفتوح عن كتابة الحروف في الجواب.',
             ['يبقى آخر الباب', 'يُنقل إلى مكان آخر: ____']),
    'WS-A': ('على الموقع اليوم: الإشارات الخمس، ثم كل إشارة في آيتها، ثم سؤال «ماذا تفعل عند الإشارة الحمراء؟». نقترح أن يبقى درسًا واحدًا، لأن الإشارات تُفهم بالمقارنة بينها.',
             ['يبقى درسًا واحدًا', 'يُقسم درسين: ثلاث إشارات، ثم إشارتان']),
    'WS-B': ('على الموقع موضع واحد من مواضع السّكت الخمسة؛ وبطاقات المواضع الأربعة الأخرى من بنود المراجعة الثالثة المفتوحة. نقترح سؤال «اسمع: وصلت أم وقفت؟» على تسجيلات السّكت.',
             ['يبقى درسًا مستقلًّا بالمواضع الخمسة', 'يبقى بموضع واحد كما اليوم']),
    'L6-A': ('ثلاثة أمثلة بتسجيل «ابدأ». درس قصير يفتح الباب.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي']),
    'L6-B': ('ست بطاقات. وفي المراجعة الثالثة بند مفتوح على مثالين (L6-B-04، L6-B-05): الكتاب يبدأ بحرف، وتسجيلك يبدأ بالحرف الذي قبله.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-C': ('ثلاثة أمثلة: الابتداء بالحرف المتحرك من المشدّد. درس قصير.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-D': ('أول دروس همزة الوصل: «أل التعريف»، وفيه تعريف همزة الوصل «رسمًا». نقترح أن يبقى التعريف في رأسه.',
             ['يبقى درسًا مستقلًّا', 'يُفصل التعريف في درس قصير قبله']),
    'L6-E': ('٢١ مثالًا للأسماء السبعة، أطول أقسام الباب. نقترح أن يُعرض مثال لكل اسم، والباقي تحت «أمثلة أخرى».',
             ['يبقى بأمثلته كلها', 'مثال لكل اسم، والباقي تحت «أمثلة أخرى»']),
    'L6-F': ('الأفعال الأربعة: «صِل» (همزة الوصل لا تُلفظ) و«ابدأ». سؤال «أيّها قرأت؟» موجود اليوم في آخر الباب على مثالين منه.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الأسماء السبعة']),
    'L6-G': ('الحكم بحركة الحرف الذي يلي الساكن. نقترح خطوات «خمّن أولًا» و«انظر هنا» على «ابدأ».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (بعده ضمة)']),
    'L6-H': ('يقابل الدرس السابق: «انظر هنا» بمثال منه (همزة + ضمة) ومثال من الدرس السابق (همزة + كسرة).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-I': ('نقترح أن يُسجّل «ابدأ» للمثالين من جديد، ثم يُبنى الدرس.',
             ['يُسجّل الابتداء من جديد ثم يُبنى الدرس', 'تبقى البطاقتان بالوصل فقط']),
}

# what each step of the live chapters does, in a line (step types of lesson.js)
STEP = {
    'learn': 'سطر «رسمًا» من قاعدتك مع الحرف وحركاته',
    'join': '«صِل»: المثال موصولًا بما بعده، مع تسجيله',
    'stop': '«قِف»: المثال موقوفًا عليه، مع تسجيله',
    'listen': '«اسمع: وصلت أم وقفت؟»',
    'letters': 'حروف الاهتزاز (ق ط ب ج د) وسائر الحروف، مع سطر «رسمًا» من قاعدتك',
    'shake': '«قِف عليها، وانظر إلى الحرف الأحمر»: يهتزّ أو يثبت، مع تسجيله',
    'pick': '«يهتزّ أم يثبت؟»',
    'marks': 'إشارات الوقف الخمس وحكم كل منها',
    'mark': 'كل إشارة في آيتها: الوصل والوقف ونصّك',
    'mq': '«ماذا تفعل عند الإشارة الحمراء؟»',
    'sakt': 'السّكت في آيته: وصلًا بسكتة، ووقفًا، مع فقرة «وصلًا» من قاعدتك',
    'rows': 'البطاقات: قاعدتك، ثم كل مثال بأزراره (صِل، قِف، ابدأ، انظر) وتسجيله',
    'hear': '«اسمع: أيّها قرأت؟» (آخر الباب)',
    'verdict': '«اسمع: تُفخّم أم تُرقّق؟» (آخر الباب)',
    'say': '«دورك»: يسجّل المتعلّم قراءته ويقارنها بقراءتك، ومعه الفاحص (آخر الباب)',
}
QMARK = re.compile('[ؐ-ؚٗ-ٟۖ-ۭ࣓-ࣿ]')   # marks the UI font lacks (HANDOFF, lesson 10)


def plain(h):
    return re.sub(r'<[^>]+>', '', h or '').strip()


def q(text):
    """Her text with each word that carries a Quranic mark in the Quranic font (as fixes.quran_font_all does)."""
    if '<' in text:
        return text
    return re.sub(r'\S+', lambda m: '<span class="q">%s</span>' % m.group(0) if QMARK.search(m.group(0)) else m.group(0), text)


def sid_of(code):
    s = re.match(r'(?:MN-)?([A-Z0-9]+-[A-Z]\d?)-', code).group(1)
    return MERGE.get(s, s)


def load(out, name='lesson-p3.html'):
    h = open(os.path.join(out, name), encoding='utf-8').read()
    m = re.search(r'const ALL = (\{.*?\});\n', h, re.S)
    return json.loads(m.group(1).replace('<\\/', '</'))


def sections(ch):
    """التفخيم from the P3 preview: sid -> {tag, quote, cards: [(code, word)], nocl: [words], roles: {guess, look, alone}}"""
    out, cur, pending = {}, None, {}
    for st in ch['steps']:
        if st['t'] in ('guess', 'worked') and 'guess' not in pending:
            pending['guess'] = (st['code'], st['word'])
        elif st['t'] == 'rows':
            codes = [(a['code'], it['word']) for it in st['items'] for a in it['acts'] if a.get('code')]
            sid = re.sub(r'^MN-', '', codes[0][0])[:4]
            cur = out[sid] = {'tag': st['tag'], 'quote': st['quote'], 'cards': codes, 'roles': dict(pending),
                              'nocl': [it['word'] for it in st['items'] if not any(a.get('code') for a in it['acts'])]}
            pending = {}
        elif st['t'] == 'judge':
            if st['kind'] == 'look':
                cur['roles']['look'] = [(c['code'], re.sub(r'<[^>]+>', '', c['word'])) for c in st['items']]
            else:
                cur['roles']['alone'] = [(c['code'], c['word']) for c in st['items'] + st['more']]
    return out


def step_codes(st):
    """(code, word) pairs a live step uses, in order."""
    t, out = st['t'], []
    if t in ('join', 'stop'):
        out = [(st['wasl'], plain(st['first']) + ' ' + plain(st['second']))] if t == 'join' else [(st['waqf'], plain(st['first']))]
    elif t in ('listen', 'pick', 'verdict'):
        out = [(i['code'], plain(i['word'])) for i in st['items']]
    elif t == 'hear':
        out = [(i['code'], said_word(i)) for i in st['items']]
    elif t in ('shake', 'say'):
        out = [(st['code'], plain(st['word']))]
    elif t in ('mark', 'sakt'):
        w = ' '.join(plain(x) for x in re.findall(r'<span class="mkw">(.*?</span>)</span>', st['pre'] + st.get('post', '')))
        out = [(c['code'], w) for c in st['clips']]
    elif t == 'rows':
        out = [(a['code'], plain(it['word'])) for it in st['items'] for a in it['acts'] if a.get('code')]
    return out


def said_word(i):
    m = re.search(r'<span class="hit">(.*?)</span>', i.get('said', ''))
    return plain(m.group(1)) if m else ''


def chapter_lessons(cid, ch, course, pool):
    """The lessons of one chapter built from the live lesson.html: [{sid, title, quote, cards, nocl, live, prop, none}]."""
    secs = {}
    order = []

    def sec(sid):
        if sid not in secs:
            secs[sid] = {'sid': sid, 'cards': [], 'nocl': [], 'live': [], 'rows': None, 'items': [], 'at': {}, 'shot': {}}
            order.append(sid)
        return secs[sid]

    shared, shared_k = [], {}   # steps without codes: they belong to every lesson of the chapter
    for k_, st in enumerate(ch['steps']):
        t = st['t']
        if t in ('chapter', 'cover', 'end'):
            continue
        if t == 'rows':
            pairs = step_codes(st)
            s = sec(sid_of(pairs[0][0]))
            s['rows'] = st
            s['shot'].setdefault(t, (k_, 0))
            for li, it in enumerate(st['items']):
                s['items'].append((k_, li, it))
                for a in it['acts']:
                    if a.get('code'):
                        s['at'].setdefault(a['code'], (k_, li))
            s['cards'] += pairs
            s['nocl'] += [plain(it['word']) for it in st['items'] if not any(a.get('code') for a in it['acts'])]
            s['live'].append((t, len(st['items']), []))
            continue
        if t in ('learn', 'letters'):
            shared.append(t)
            shared_k[t] = k_
            continue
        if t in ('mq', 'marks'):
            sec('WS-A')['shot'].setdefault(t, (k_, 0))
            sec('WS-A')['live'].append((t, len(st.get('items') or st.get('marks') or []), []))
            continue
        pairs = step_codes(st)
        by = {}
        for c, w in pairs:
            by.setdefault(sid_of(c), []).append((c, w))
        for sid, ps in by.items():
            s = sec(sid)
            mine = {c for c, _ in ps}   # the lesson's own item in a step the whole chapter shares (hear, verdict, pick, listen)
            s['shot'].setdefault(t, (k_, next((j for j, x in enumerate(st.get('items', [])) if x.get('code') in mine), 0)))
            for c, _ in ps:   # in listen and pick a card is one item of the step
                li = next((j for j, x in enumerate(st.get('items', [])) if x.get('code') == c), 0) if t in ('listen', 'pick') else 0
                s['at'].setdefault(c, (k_, li))
            if cid in ('haraka', 'sakin', 'waqf') and t not in ('say',):
                s['cards'] += [p for p in ps if p[0] not in {c for c, _ in s['cards']}]
            s['live'].append((t, 1 if t in ('mark', 'sakt') else len(ps), [w for _, w in ps]))
    titles = {}
    for c in course['chapters']:
        for s in c['sections']:
            titles[MERGE.get(s['id'], s['id'])] = re.sub(r'^\d+-\s*', '', s['title'].split(' — ')[0]).strip()
    paras = {s['id']: s['rule'] for c in course['chapters'] for s in c['sections']}
    out = []
    for sid in order:
        s = secs[sid]
        for t in shared:
            s['live'].insert(0, (t, 0, []))
            s['shot'][t] = (shared_k[t], 0)
        if s['rows']:
            title, quote = s['rows']['tag'], s['rows']['quote']
        else:
            title = q(titles[sid])
            quote = []
            for src, k, head in HAND[sid]:
                p = paras[src][k]
                assert p.startswith(head), (sid, k, p[:30])
                quote.append(q(p))
        times = [it for it in pool if it['k'] == 'time' and sid_of(it['code']) == sid]
        cond, r3 = [], False
        if s['rows']:
            from book_chapters import RULES, has_quran
            # her own words, as edited at her review-3 request (fixes.py), differ from the book's paragraphs
            raw = ' '.join(paras[a][b] for a, b in RULES.get(sid, []))
            # punctuation the site drops for display (dashes, braces, list numbers «1-», «ب-») is not an edit
            flat = lambda t: re.sub(r'[\s\u0640*\-–{}]+', '', re.sub(r'(?:^|(?<=\s))(?:[0-9٠-٩]+|[أابجده])\s*[-–]', ' ', re.sub(r'\(\s*\)', '', plain(t))))
            r3 = flat(' '.join(quote)) != flat(raw)
            if sid in COND:   # the rule is only a heading; her conditions are a column of her table
                tab = next(t for c in course['chapters'] for x in c['sections'] if x['id'] == sid for t in x['tables'])
                for row in tab[1:]:
                    cells = [x.strip() for x in row if x.strip()]
                    words = [x for x in cells if has_quran(x)]
                    cond += [(x, words[0] if words else '') for x in cells if not has_quran(x)]
        s.update(title=title, quote=quote, times=times, cond=cond, r3=r3)
        s['prop'] = proposals(cid, s, secs)
        out.append(s)
    return out


def proposals(cid, s, secs):
    """The steps proposed for a lesson (not on the site): P3's shape where the section has a clear verdict, else the
    questions the live chapter already asks, placed in the lesson itself."""
    sid, cards = s['sid'], []
    for c, w in s['cards']:
        if c not in {x for x, _ in cards}:
            cards.append((c, w))
    words = one_per_word(sid, cards)
    p = []
    if sid in NONE:
        return p
    if sid in VERDICT:
        qn, v = VERDICT[sid]
        g = words[0]
        rest = words[1:]
        if sid in MIX:
            look = rest[:1] + one_per_word(MIX[sid], secs[MIX[sid]]['cards'])[:1]
        else:
            look = rest[:2]
        alone = [w for w in rest if w not in look] or [g]
        s['roles'] = {'guess': [g[0]], 'look': [c for c, _ in look], 'alone': [alone[0][0]]}
        p += [('خمّن أولًا', '«%s» على %s، بلا أحمر ولا نتيجة؛ الجواب بعد القاعدة' % (qn, wq(g))),
              ('مثال محلول', 'المثال نفسه: الضغطة الأولى تُظهر الحرف بالأحمر، والثانية قاعدتك بنصّها والجواب: %s' % v),
              ('انظر هنا', 'السؤال نفسه على %s، والحرف أحمر' % '، '.join(wq(x) for x in look)),
              ('وحدك', 'السؤال نفسه على %s كما في المصحف (بلا أحمر)، ثم «مثال آخر» من بقية الأمثلة (%d)' % (wq(alone[0]), max(len(alone) - 1, 0)))]
    else:
        live_hear = [x for x in s['live'] if x[0] in ('hear', 'listen')]
        two = [c for c, _ in cards if c[-1] in 'WQB']
        modes = {c[-1] for c in two}
        if live_hear and len(secs) > 1:
            p.append(('بعد الأمثلة', 'سؤال %s الذي في آخر الباب اليوم يأتي في هذا الدرس بعد أمثلته' % ('«وصلت أم وقفت؟»' if live_hear[0][0] == 'listen' else '«أيّها قرأت؟»')))
        elif len(modes) > 1 and not live_hear:
            pair = '«وصلت أم وقفت؟»' if modes >= {'W', 'Q'} else '«أيّها قرأت؟»'
            p.append(('سؤال جديد', '%s على أمثلة الدرس التي لها تسجيلان (%s)' % (pair, '، '.join({'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}[m] for m in 'WQB' if m in modes))))
        if sid in TIME_RULE:
            p.append(('الزمن بالخرز', '«كم زمن لفظ الأحمر؟» على أمثلة الدرس كلها، والجواب من قاعدتك: %s (%s، لأن تعليق البطاقة لا يذكر الزمن)' % (TIME_RULE[sid], ('في «مراجعة اليوم» اليوم %d منها فقط' % len(s['times'])) if s['times'] else 'وليست في «مراجعة اليوم» اليوم')))
        elif s['times']:
            p.append(('الزمن بالخرز', '«كم زمن لفظ الأحمر؟» على %d من تسجيلات الدرس، في الدرس نفسه (هو اليوم في «مراجعة اليوم» وحدها)' % len(s['times'])))
    if not any(x[0] == 'say' for x in s['live']) and words:
        p.append(('دورك', '«دورك» على %s، فيكون لكل درس «دورك» (اليوم واحد في آخر الباب)' % wq(words[0])))
    return p


def one_per_word(sid, cards):
    """One card per word; in الابتداء only the «ابدأ» clips (the question is how to start)."""
    if sid.startswith('L6-'):
        cards = [cw for cw in cards if cw[0].endswith('-B')]
    out = []
    for c, w in cards:
        if w and w not in {x for _, x in out}:
            out.append((c, w))
    return out


def wq(cw):
    return '<span class="q">%s</span>' % cw[1]


# ---------------------------------------------------------------------------------------------------------------------
# The ten files (Dr. Ayman, 6 Dec: «Spilt it»): 01 key terms, then one file per chapter in the book's order. Every point
# (a lesson's title, her rule, each card, each step, our summary, each option group) has «رأينا وتوصيتنا» (our view, in
# our own words: «Add your opinion and recommendation») and a «ملاحظتك» field under it («Leave a place for comment for
# every point»). Each card shows its ayah, who reads each clip and a screenshot of the live site («Add ayahs and who read
# it and all a screen shot of each»).

FILES = [('01', 'terms', 'كلمات مفتاحيّة')] + [('%02d' % (k + 2), c, None) for k, c in enumerate(ORDER)]
REC = {'L6-E': 1}   # the option our opinion recommends, when it is not the first
LIVE_VIEW = {
    'learn': 'لا ملاحظة.', 'letters': 'لا ملاحظة.', 'join': 'لا ملاحظة.', 'stop': 'لا ملاحظة.',
    'listen': 'نوصي بإبقائه: يميّز المتعلّم الوصل من الوقف بأذنه.',
    'shake': 'لا ملاحظة.', 'pick': 'نوصي بإبقائه؛ وفي الدرسين المقترحين يأتي على أمثلة كل درس.',
    'marks': 'لا ملاحظة.', 'mark': 'لا ملاحظة.', 'mq': 'نوصي بإبقائه.', 'sakt': 'لا ملاحظة.',
    'rows': 'لقطة كل بطاقة مع البطاقة أعلاه.',
    'hear': 'نوصي بإبقائه، وبأن يأتي بعد أمثلة الدرس نفسه بدل آخر الباب.',
    'verdict': 'في المعاينة تحلّ محلّه «انظر هنا» و«وحدك» داخل كل درس (قرار د. أيمن). يحتاج موافقتك.',
    'say': 'لا ملاحظة.', 'time': 'لا ملاحظة.',
}
PROP_VIEW = {
    'خمّن أولًا': 'نوصي به: يفكّر المتعلّم قبل أن يرى القاعدة، ولا نتيجة تُحسب. هل هذا المثال أوضح بداية؟',
    'مثال محلول': 'نوصي به: يرى الحرف بالأحمر، ثم قاعدتك بنصّها والجواب.',
    'انظر هنا': 'نوصي به على مثالين، والحرف أحمر؛ واحد لكل حكم حين يكون في الدرس حكمان.',
    'وحدك': 'نوصي به: السؤال كما في المصحف بلا أحمر، و«مثال آخر» لمن أراد.',
    'بعد الأمثلة': 'نوصي به: يقترب السؤال من أمثلته.',
    'سؤال جديد': 'سؤال ليس في الباب اليوم؛ يحتاج موافقتك.',
    'الزمن بالخرز': 'نوصي به: الخرز يعني الزمن في الموقع كله.',
    'دورك': 'نوصي به، فيقرأ المتعلّم بعد كل قاعدة. وإن رأيتِ الدرس طويلًا فيكفي «دورك» في آخر الباب.',
}
CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Readex Pro',sans-serif;color:#2B2118;background:#fff}
#src{position:absolute;left:-9999px;top:0;width:690px}
.page{width:794px;height:1123px;padding:40px 52px 44px;position:relative;overflow:hidden;page-break-after:always;direction:rtl}
.page .n{color:#8A6416;font-size:12px;font-weight:600;margin-bottom:6px;display:flex;justify-content:space-between}
.page .foot{position:absolute;bottom:18px;left:52px;right:52px;font-size:10px;color:#999;text-align:center}
.blk{margin:0 0 12px;direction:rtl}
.q{font-family:'Amiri Quran',serif;font-size:1.2em;line-height:1.9}
h1{font-size:26px;margin:0 0 6px;color:#2E2A1A}
h2{font-size:20px;margin:0 0 2px;color:#2E2A1A}
b.h{display:block;font-size:12.5px;color:#8A6416;margin-bottom:4px}
.rule{background:#FBF3E2;border-right:4px solid #C9A24A;padding:8px 12px;font-size:13.5px;line-height:1.85}
.mine{background:#F3F6F0;border:1px dashed #9BB08A;padding:8px 12px;font-size:13px;line-height:1.75}
.view{background:#F3F6F0;border-right:3px solid #9BB08A;padding:4px 10px;font-size:12px;line-height:1.65;margin-top:6px}
.view b{color:#4C6B3F;font-weight:600}
.lab{font-size:11.5px;color:#8A6416;margin:5px 0 2px}
.field{border:1px solid #bbb;border-radius:6px;background:#fcfcfc;height:46px}
.field.big{height:110px}
.field.one{height:30px}
.opt{display:flex;align-items:center;gap:10px;font-size:13.5px;margin:5px 0}
.box{width:16px;height:16px;border:1.5px solid #2B2118;border-radius:3px;flex:none}
.small{font-size:11.5px;color:#666}
.card{border:1px solid #E6DCC8;border-radius:8px;padding:10px 12px}
.card .row{display:flex;gap:14px;align-items:flex-start}
.card .info{flex:1;min-width:0}
.card .w{font-family:'Amiri Quran',serif;font-size:24px;line-height:2.3;margin-top:4px}
.clips{font-size:11.5px;line-height:1.7;margin:2px 0 6px}
.clips code{direction:ltr;display:inline-block;color:#555;font-size:10.5px}
.ayah{font-size:12px;line-height:1.6;background:#FBF8F1;border-radius:6px;padding:4px 8px}
.ayah .q{font-size:15px;line-height:2}
.ayah u{text-decoration-color:#8A6416;text-decoration-thickness:1.5px;text-underline-offset:5px}
img.shot{width:205px;height:auto;border:1px solid #ccc;border-radius:6px;flex:none}
.noshot{width:205px;flex:none;border:1px dashed #C9A24A;border-radius:6px;padding:14px 8px;text-align:center;font-size:12px;color:#7A5410}
.chip{flex:none;font-size:10.5px;border-radius:9px;padding:0 8px;line-height:18px;display:inline-block}
.chip.live{background:#E4EFE0;color:#2F5A2A}
.chip.prop{background:#F6E7C8;color:#7A5410}
.stephd{font-size:13px;line-height:1.7}
.stephd .l{color:#8A6416;font-weight:600}
.warn{background:#FFF8E6;border:1.5px solid #C9A24A;border-radius:6px;padding:8px 12px;font-size:13px;line-height:1.8}
.toc{font-size:13px;line-height:1.85}
.cover p{font-size:14.5px;line-height:2}
.dense .card .w{font-size:20px}.dense .ayah .q{font-size:13px;line-height:1.75}.dense .rule{font-size:12px;line-height:1.65}
"""
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@400;600;700&family=Amiri+Quran&display=swap" rel="stylesheet">'
LIVE = '<span class="chip live">على الموقع اليوم</span>'
PROP = '<span class="chip prop">مقترح</span>'


def underline(words, span):
    if not span:
        return ' '.join(words)
    i, j = span
    return ' '.join(words[:i] + ['<u>' + ' '.join(words[i:j]) + '</u>'] + words[j:])


class Ayat:
    """Each clip's ayah from quran.json. ayat.locate (the site's own lookup, left unchanged so a site build is unaffected)
    first; then, for the maps only: an MN- cut's source ayah (review-3 csv), al-Minshawi's approved cuts from the approved
    list's context and note, and the ayah number at the end of a clip's context when its words occur in several places."""
    AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

    def __init__(self, book):
        import ayat, csv
        self.ayat = ayat
        self.text, self.n, self.clip = ayat.load(book)
        Q = json.load(open(os.path.join(book, 'quran.json'), encoding='utf-8'))
        self.sura = {s['id']: s['name'] for s in Q}
        self.key, self.ctx = {}, {}
        course = json.load(open(os.path.join(book, 'course.json'), encoding='utf-8'))
        for ch in course['chapters']:
            for sec in ch['sections']:
                for r in sec['recs']:
                    self.ctx[r['code']] = r['context']
                    if r['code'] not in self.clip:   # his approved cuts: the words from the note («الكلمة: …», «صِل: …»)
                        self.clip[r['code']] = '⟦%s⟧' % r['note'].split('|')[0].split(':', 1)[-1].strip()
                        self.clip[r['code'] + '#ctx'] = r['context']
        mn = os.path.join(book, 'review-3_minshawi-new-cuts.csv')
        if os.path.exists(mn):
            for r in csv.DictReader(open(mn, encoding='utf-8-sig')):
                self.key[r['code']] = (int(r['sura']), int(r['ayah']))
                self.clip.setdefault(r['code'], '⟦%s⟧' % r['words'])

    def where(self, keys):
        if len(keys) > 1:
            return 'سورة %s، الآيتان %d و%d' % (self.sura[keys[0][0]], keys[0][1], keys[-1][1])
        return 'سورة %s، الآية %d' % (self.sura[keys[0][0]], keys[0][1])

    def by_number(self, code):
        """The ayah whose number ends the clip's context, among the ayat holding its words."""
        ctx = self.ctx.get(code) or self.ctx.get(re.sub(r'^MN-', '', code)) or ''
        m = re.search(r'([٠-٩0-9]+)\s*$', ctx.strip())
        if not m:
            return None
        num = int(m.group(1).translate(self.AR))
        words = self.ayat.strip(self.clip.get(code + '#ctx') or self.clip.get(code) or ctx)
        hits = [k for k, v in self.n.items() if k[1] == num and words and words in v]
        if not hits:   # the whole context: the clip's own words may be a few
            whole = self.ayat.strip(ctx)
            hits = [k for k, v in self.n.items() if k[1] == num and whole and whole in v]
        if len(hits) == 1:
            return [hits[0]]
        # last: among the ayat with that number, the one sharing most of the context's words (spellings differ a little)
        cw = set(self.ayat.strip(ctx).split())
        if len(cw) < 4:
            return None
        score = sorted(((len(cw & set(v.split())) / len(cw), k) for k, v in self.n.items() if k[1] == num), reverse=True)
        if score and score[0][0] >= 0.6 and (len(score) == 1 or score[1][0] < score[0][0] - 0.3):
            return [score[0][1]]
        return None

    def find(self, codes):
        """(keys, span) for a card or a clip, or (None, None)."""
        for c in codes:
            base = re.sub(r'^MN-', '', c)
            for cc in (c, base):
                k = ([self.key[cc]] if cc in self.key else None) or self.ayat.locate(cc, self.text, self.n, self.clip) or self.by_number(cc)
                if k:
                    span = self.ayat.word_span(cc, k, self.text, self.clip) or (self.ayat.word_span(base, k, self.text, self.clip) if cc != base else None)
                    return k, span
        return None, None

    def of(self, codes, ay=None):
        """The ayah block for a card: sura and ayah, the text from quran.json with the card's words underlined."""
        if ay:
            keys = [(ay['s'], ay['a'] + k) for k in range(ay.get('n', 1))]
            span = ay.get('w')
        else:
            keys, span = self.find(codes)
        if not keys:
            return None
        words = ' '.join(self.text[k] for k in keys).split(' ')
        return '<div class="ayah"><b>%s</b>%s<br><span class="q">%s</span></div>' % (
            self.where(keys), '' if span else ' <span class="small">(لم تُحدَّد كلمات البطاقة في الآية)</span>', underline(words, span))


def shot_html(shots, key, alt='لا لقطة'):
    f = shots.get(key)
    if not f:
        return '<div class="noshot">%s</div>' % alt
    return '<img class="shot" src="data:image/jpeg;base64,%s">' % f


def load_shots(d):
    """(page, ch, i, li) -> base64 JPEG, resized to 410 px wide (twice its printed width), quality 68."""
    import base64, io
    from PIL import Image
    out = {}
    for r in json.load(open(os.path.join(d, 'shots.json'))):
        im = Image.open(os.path.join(d, r['file'])).convert('RGB')
        im = im.resize((410, round(im.height * 410 / im.width)), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=68, optimize=True, progressive=True)
        out[(r['page'], r['ch'], r['i'], r['li'])] = base64.b64encode(b.getvalue()).decode()
    return out


class Book:
    """The blocks of one file; the page script lays them out on A4 pages and finds each field's box."""
    def __init__(self, num):
        self.num, self.blocks, self.names, self.pending = num, [], [], ''

    def heading(self, html):
        """A section heading travels with the block after it, so it never ends a page alone."""
        self.pending += html

    def add(self, html, head, newpage=False):
        html, self.pending = self.pending + html, ''
        self.blocks.append('<div class="blk"%s data-head="%s">%s</div>' % (' data-newpage="1"' if newpage else '', head.replace('"', '&quot;'), html))

    def field(self, name, kind=''):
        name = '%s-%s' % (self.num, name)
        assert name not in self.names, name
        self.names.append(name)
        return '<div class="lab">ملاحظتك</div><div class="field %s" data-f="%s"></div>' % (kind, name)

    def box(self, name):
        name = '%s-%s' % (self.num, name)
        assert name not in self.names, name
        self.names.append(name)
        return '<span class="box" data-c="%s"></span>' % name

    def point(self, head, body, view, name, newpage=False):
        self.add('%s<div class="view"><b>رأينا وتوصيتنا:</b> %s</div>%s' % (body, q(view) if view else 'لا ملاحظة.', self.field(name)), head, newpage)


def reader(code, cap, readers):
    if code.startswith('MN-') or 'بصوت المنشاوي' in (cap or '') or readers.get(code) == 'minshawi':
        return 'بصوت المنشاوي'
    return 'بصوت المؤلّفة'


MODE = {'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}


def card_view(sid, codes, roles, left_out, ayah_ok, has_clip):
    v = []
    for role, name in (('guess', '«خمّن أولًا» و«المثال المحلول»'), ('look', '«انظر هنا»'), ('alone', '«وحدك»')):
        if set(codes) & set(roles.get(role, [])):
            v.append('نقترحه مثال %s.' % name)
    if not has_clip:
        v.append('بلا تسجيل: نوصي بتسجيله إن أردتِه في الدرس، أو يبقى في الكتاب وحده.')
    if any(c.startswith('MN-') for c in codes):
        v.append('بصوت المنشاوي مكان تسجيلك المؤقت (المراجعة الثالثة).')
    pre = {re.sub(r'^MN-', '', c)[:-2] for c in codes}
    gone = [c for c in left_out if c[:-2] in pre and c not in codes and 'MN-' + c not in codes]
    if gone:
        v.append('تسجيل %s لهذا المثال لم يجتز فحص الكلام، فليس على البطاقة.' % '، '.join('«%s» (%s)' % (MODE.get(c[-1], c[-1]), c) for c in gone))
    for k, note in CARD_NOTE.items():
        if any(re.sub(r'^MN-', '', c).startswith(k) for c in codes):
            v.append(note)
    if has_clip and not ayah_ok:
        v.append('لم نحدّد آيته: كلماته في أكثر من موضع.')
    return ' '.join(v) or 'لا ملاحظة.'


def rule_view(sid, hand):
    if hand:
        return 'اخترنا هذه الفقرات من الكتاب بأيدينا، لأن هذا الباب على الموقع لا يقتبس القاعدة كاملة. نرجو التأكد أنها القاعدة كاملة.'
    from book_chapters import RULES
    other = {s for s, _ in RULES.get(sid, []) if s != sid}
    if other:
        return 'جزء من هذا النص تحت القسم المجاور في الكتاب (%s)؛ أخذناه لأنه قاعدة هذا القسم. نرجو التأكد.' % '، '.join(sorted(other))
    if sid in COND:
        return 'القاعدة على الموقع عنوانها وحده، وشروطها في عمود من جدولك نقلناه هنا بنصّه. نرجو أن تخبرينا: هل نعرض هذه الشروط مع القاعدة في الدرس؟'
    return 'لا ملاحظة.'


def lesson_points(B, ch_title, k, n, L, opinion, opts, ctx):
    """One lesson: every point with our view and her field."""
    sid = L['sid']
    head = 'باب «%s» · الدرس %d من %d · %s' % (ch_title, k, n, sid)
    hand = not L['rows']
    tv = ('العنوان من عنوان القسم في الكتاب%s. نوصي بإبقائه.' % ('، ويجمع جدولي القسم' if sid in ('L3-A', 'L3-B') else '')) if hand else 'هو عنوان القسم كما على الموقع اليوم. نوصي بإبقائه.'
    B.point(head, '<b class="h">الدرس %d · عنوانه</b><h2>%s</h2>' % (k, L['title']), tv, '%s-title' % sid, newpage=True)
    rule = '<br>'.join(L['quote'])
    if L.get('cond'):
        rule += '<br><b>ومن جدولك:</b><br>' + '<br>'.join('– %s%s' % (c, ': <span class="q">%s</span>' % w if w else '') for c, w in L['cond'])
    if L.get('r3'):
        rule += '<br><span class="small">(بتعديلك في المراجعة الثالثة)</span>'
    B.point(head, '<b class="h">القاعدة بنصّها من الكتاب</b><div class="rule">%s</div>' % rule, rule_view(sid, hand), '%s-rule' % sid)
    if sid in NONE:
        B.add('<div class="warn">%s</div>' % NONE[sid], head)
    # the cards
    cards = ctx['cards'](L)
    B.heading('<b class="h">الأمثلة (%d)</b>' % len(cards))
    for j, c in enumerate(cards, 1):
        clips = ''.join('<div>%s · %s · %s</div>' % ('<code>%s</code>' % code, plain(lab), reader(code, cap, ctx['readers'])) for code, lab, cap in c['clips']) or '<div>بلا تسجيل</div>'
        ay = ctx['ayat'].of([x for x, _, _ in c['clips']], c.get('ay')) if c['clips'] else None
        body = '<div class="card"><div class="row"><div class="info"><b class="h">مثال %d</b><div class="w">%s</div><div class="clips">%s</div>%s</div>%s</div></div>' % (
            j, c['word'], clips, ay or ('<div class="ayah small">لم تُحدَّد الآية</div>' if c['clips'] else ''), shot_html(ctx['shots'], c.get('shot'), 'لا تسجيل ولا لقطة' if not c['clips'] else 'لا لقطة'))
        B.point(head, body, card_view(sid, [x for x, _, _ in c['clips']], ctx['roles'](L), ctx['left_out'], bool(ay), bool(c['clips'])), '%s-card%02d' % (sid, j))
    lo = [c for c in ctx['left_out'] if sid_of(c) == sid and not any(c[:-2] == re.sub(r'^MN-', '', x)[:-2] for cc in cards for x, _, _ in cc['clips'])]
    if lo:
        B.point(head, '<b class="h">أمثلة تُركت لأن تسجيلها لم يجتز فحص الكلام</b><div class="clips">%s</div>' % '، '.join('<code>%s</code>' % c for c in lo),
                'ليست على الموقع. هل تُسجَّل من جديد، أم تبقى في الكتاب وحده؟', '%s-leftout' % sid)
    # the steps
    B.heading('<b class="h">خطوات الدرس</b>')
    j = 0
    for t, txt, key in ctx['live'](L):
        j += 1
        B.point(head, '<div class="card"><div class="row"><div class="info stephd">%s<br>%s</div>%s</div></div>' % (LIVE, txt, shot_html(ctx['shots'], key, 'لقطات البطاقات أعلاه' if t == 'rows' else 'لا لقطة')),
                LIVE_VIEW.get(t, 'لا ملاحظة.'), '%s-step%02d' % (sid, j))
    for lab, txt, key in ctx['prop'](L):
        j += 1
        B.point(head, '<div class="card"><div class="row"><div class="info stephd">%s <span class="l">%s</span><br>%s</div>%s</div></div>' % (PROP, lab, txt, shot_html(ctx['shots'], key, 'مقترح، لا لقطة')),
                PROP_VIEW.get(lab, 'لا ملاحظة.'), '%s-step%02d' % (sid, j))
    if not ctx['prop'](L) and sid not in NONE:
        B.add('<div class="small">%s لا خطوة جديدة مقترحة لهذا الدرس.</div>' % PROP, head)
    # our summary, the options, another title, her notes
    B.add('<b class="h">رأينا ومقترحنا (خلاصة الدرس)</b><div class="mine">%s</div>%s' % (q(opinion), B.field('%s-summary' % sid)), head)
    rec = REC.get(sid, 0)
    opt = ''.join('<div class="opt">%s%s</div>' % (B.box('%s-o%d' % (sid, j)), q(o)) for j, o in enumerate(opts + ['غير ذلك (اكتبيه في الملاحظة)']))
    B.point(head, '<b class="h">خياركِ</b>%s' % opt, 'نوصي بـ«%s».' % opts[rec], '%s-options' % sid)
    B.add('<b class="h">عنوان آخر للدرس (إن أردتِ)</b><div class="field one" data-f="%s-%s-newtitle"></div>' % (B.num, sid), head)
    B.names.append('%s-%s-newtitle' % (B.num, sid))
    B.add('<b class="h">تعديلكِ أو ملاحظتكِ على الدرس كله</b><div class="field big" data-f="%s-%s-note"></div>' % (B.num, sid), head)
    B.names.append('%s-%s-note' % (B.num, sid))


def cover_html(num, title, what, n_lessons):
    items = ''.join('<li>%s</li>' % w for w in what)
    return f"""<div class="cover"><div class="n" style="color:#8A6416;font-weight:600">السنية في التلاوة العملية · خريطة الدروس للمراجعة · الملف {num} من 10</div>
<h1>{title}</h1>
<p>هذا الملف واحد من عشرة: «كلمات مفتاحيّة»، ثم ملف لكل باب بترتيب الكتاب. {'وفي هذا الباب %d دروس مقترحة، درس لكل قسم من أقسامه في الكتاب.' % n_lessons if n_lessons else ''}</p>
<b class="h">ما الذي نرجو مراجعته</b><ul style="font-size:14px;line-height:1.9;margin:0 0 10px">{items}</ul>
<b class="h">كيف تملئين الحقول</b>
<p>تحت كل نقطة: «رأينا وتوصيتنا» (كلامنا نحن، لا من الكتاب)، ثم حقل «ملاحظتك» تكتبين فيه رأيك في تلك النقطة. وفي آخر كل درس خيارات تضعين على أحدها علامة، وحقل لعنوان آخر، وحقل لملاحظتك على الدرس كله.</p>
<p>الحقول قابلة للكتابة في برامج قراءة PDF (مثل Adobe Acrobat Reader، أو «المعاينة» على Mac)، ثم يُحفظ الملف. ويمكن أيضًا طباعته والكتابة عليه.</p>
<p>اللقطات من الموقع كما يراه المتعلّم على الهاتف اليوم. ما كُتب عليه «مقترح» ليس على الموقع بعد.</p></div>"""


PAGE_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, pdf] = process.argv.slice(1);
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 } });
  await pg.goto('file://' + src);
  await pg.evaluate(() => Promise.all(['16px "Readex Pro"', '600 16px "Readex Pro"', '16px "Amiri Quran"'].map((f) => document.fonts.load(f, 'اب'))).then(() => document.fonts.ready));
  await pg.evaluate(() => Promise.all([...document.images].map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; }))));
  await pg.waitForTimeout(800);
  const fonts = await pg.evaluate(() => [document.fonts.check('16px "Readex Pro"'), document.fonts.check('16px "Amiri Quran"', 'اب')]);
  const res = await pg.evaluate(() => {
    const bad = [], dense = []; let page = null, body = null, head = null;
    const fits = () => body.lastElementChild.getBoundingClientRect().bottom <= page.getBoundingClientRect().bottom - 44;
    const newPage = (h) => { page = document.createElement('div'); page.className = 'page';
      page.innerHTML = '<div class="n"><span></span><span class="pn"></span></div><div class="foot"></div>'; page.querySelector('.n span').textContent = h;
      body = document.createElement('div'); page.insertBefore(body, page.querySelector('.foot')); document.body.appendChild(page); head = h; };
    for (const blk of [...document.getElementById('src').children]) {
      const h = blk.dataset.head;
      if (!page || blk.dataset.newpage || (h !== head && blk.dataset.head && !body.children.length)) newPage(h);
      body.appendChild(blk);
      if (fits()) continue;
      if (body.children.length > 1) { body.removeChild(blk); newPage(h); body.appendChild(blk); }
      if (!fits()) { blk.classList.add('dense'); dense.push(document.querySelectorAll('.page').length); }
      if (!fits()) bad.push(document.querySelectorAll('.page').length);
    }
    document.getElementById('src').remove();
    const pages = [...document.querySelectorAll('.page')];
    pages.forEach((p, k) => { p.querySelector('.foot').textContent = (k + 1) + ' / ' + pages.length; });
    const boxes = [...document.querySelectorAll('[data-f],[data-c]')].map((e) => { const r = e.getBoundingClientRect(); const P = e.closest('.page'); const pr = P.getBoundingClientRect();
      return { name: e.dataset.f || e.dataset.c, check: !!e.dataset.c, page: pages.indexOf(P), x: r.left - pr.left, y: r.top - pr.top, w: r.width, h: r.height }; });
    return { bad, dense, boxes, n: pages.length };
  });
  await pg.pdf({ path: pdf, width: '794px', height: '1123px', printBackground: true, margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  console.log(JSON.stringify(Object.assign(res, { fonts }))); await b.close();
})();"""


def render(B, path):
    body = ''.join(B.blocks).replace('ٞ', 'ࣱ')
    # a mark alone (after a bracket, a space or a tag) is drawn on a tatweel, as on marks.html; ۥ ۦ are letters and need none
    body = re.sub('(?<=[(\\s>])([ً-ٰٟۖ-ۤۧ-ࣰۭ-ࣲ]+)', 'ـ\\1', body)
    src = path[:-4] + '.html'
    open(src, 'w', encoding='utf-8').write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body><div id="src">{body}</div></body></html>')
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    r = subprocess.run(['node', '-e', PAGE_JS, os.path.abspath(src), os.path.abspath(path)], capture_output=True, text=True, env=env)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    res = json.loads(r.stdout)
    if not all(res['fonts']):
        raise SystemExit('lesson map: a font did not load: %s' % res['fonts'])
    if res['bad']:
        raise SystemExit('lesson map: %s: blocks taller than a page on pages %s' % (path, res['bad']))
    boxes = res['boxes']
    assert sorted(b['name'] for b in boxes) == sorted(B.names), set(B.names) ^ {b['name'] for b in boxes}
    doc = pymupdf.open(path)
    assert doc.page_count == res['n']
    f = 72 / 96
    for bx in boxes:
        page = doc[bx['page']]
        w = pymupdf.Widget()
        w.field_name = bx['name']
        w.rect = pymupdf.Rect(bx['x'] * f, bx['y'] * f, (bx['x'] + bx['w']) * f, (bx['y'] + bx['h']) * f)
        assert page.rect.contains(w.rect), bx
        if bx['check']:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
        else:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
            w.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE if bx['h'] > 32 else 0
            w.text_fontsize = 10
            w.field_label = 'ملاحظتك'
        page.add_widget(w)
    groups = make_radio(doc)   # each option group: one choice only
    doc.save(path + '.tmp', garbage=3, deflate=True); doc.close(); os.replace(path + '.tmp', path)
    check_fields(path, len(boxes))
    os.remove(src)
    return {'pages': res['n'], 'boxes': sum(b['check'] for b in boxes), 'text': sum(not b['check'] for b in boxes), 'groups': len(groups),
            'dense': res['dense'], 'bytes': os.path.getsize(path)}


def make_radio(doc, pat=re.compile(r'^(.*)-o(\d+)$')):
    """Turns each set of tick boxes «<name>-oN» into one radio field «<name>-choice» (one choice only): a parent field
    with the boxes as its kids, each kid's on-state named oN."""
    groups = {}
    for page in doc:
        for w in page.widgets():
            m = pat.match(w.field_name or '')
            if m and w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
                groups.setdefault(m.group(1), []).append((int(m.group(2)), w.xref))
    cat = doc.pdf_catalog()
    t, fields = doc.xref_get_key(cat, 'AcroForm/Fields')
    refs = re.findall(r'(\d+) 0 R', fields)
    for name, kids in groups.items():
        kids.sort()
        parent = doc.get_new_xref()
        doc.update_object(parent, '<< /FT /Btn /Ff 49152 /T (%s-choice) /V /Off /Kids [%s] >>' % (name, ' '.join('%d 0 R' % x for _, x in kids)))
        for j, x in kids:
            for k in ('FT', 'T', 'Ff', 'V', 'DV', 'TU'):
                doc.xref_set_key(x, k, 'null')
            doc.xref_set_key(x, 'Parent', '%d 0 R' % parent)
            for ap in ('AP/N', 'AP/D'):
                tt, v = doc.xref_get_key(x, ap)
                if tt == 'dict':
                    on = [s for s in re.findall(r'/(\w+)\s', v) if s != 'Off']
                    if on:
                        doc.xref_set_key(x, ap, v.replace('/' + on[0] + ' ', '/o%d ' % j))
            doc.xref_set_key(x, 'AS', '/Off')
            if str(x) in refs:
                refs.remove(str(x))
        refs.append(str(parent))
    doc.xref_set_key(cat, 'AcroForm/Fields', '[%s]' % ' '.join('%s 0 R' % r for r in refs))
    return groups


def check_fields(pdf, n):
    """Fill every field in a copy (each radio group: its last option), save, reopen and read each value back."""
    doc = pymupdf.open(pdf)
    seen, pick = 0, {}
    for page in doc:
        for w in page.widgets():
            seen += 1
            if w.field_type == pymupdf.PDF_WIDGET_TYPE_RADIOBUTTON:
                pick[w.field_name] = w.xref
    for page in doc:
        for w in page.widgets():
            if w.field_type == pymupdf.PDF_WIDGET_TYPE_RADIOBUTTON:
                if pick[w.field_name] == w.xref:
                    w.field_value = w.on_state(); w.update()
            else:
                w.field_value = w.on_state() if w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX else 'تجربة ' + w.field_name
                w.update()
    assert seen == n, (seen, n)
    tmp = pdf + '.filltest.pdf'
    doc.save(tmp); doc.close()
    doc = pymupdf.open(tmp)
    on = {}
    for page in doc:
        for w in page.widgets():
            if w.field_type == pymupdf.PDF_WIDGET_TYPE_RADIOBUTTON:
                if doc.xref_get_key(w.xref, 'AS')[1] != '/Off':
                    on.setdefault(w.field_name, []).append(w.xref)
            else:
                ok = (w.field_value not in (False, 'Off', '', None)) if w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX else (w.field_value == 'تجربة ' + w.field_name)
                assert ok, ('field not filled', w.field_name, w.field_value)
    assert on == {k: [x] for k, x in pick.items()}, ('radio groups', pick, on)
    doc.close(); os.remove(tmp)


def live_items(L, cid):
    """The live steps of a lesson, one per kind: (kind, line, screenshot key)."""
    agg = {}
    for t, n, ws in L['live']:
        a = agg.setdefault(t, [t, 0, []])
        a[1] += n
        a[2] += ws
    out = []
    for t, n, ws in agg.values():
        txt = STEP[t]
        if t in ('hear', 'listen', 'pick', 'verdict', 'mq', 'shake', 'say') and n:
            ex = '، '.join('<span class="q">%s</span>' % w for w in dict.fromkeys(ws) if w)
            txt += ': %d %s' % (n, 'سؤال' if t not in ('say', 'shake') else 'مثال') + (' (%s)' % ex if ex else '')
        elif t in ('join', 'stop', 'mark', 'sakt'):
            txt += ' (%d)' % n
        key = None if t == 'rows' or t not in L['shot'] else ('lesson.html', cid) + L['shot'][t]
        out.append((t, txt, key))
    if L.get('times'):
        out.append(('time', '«كم زمن لفظ الأحمر؟» بالخرز، في «مراجعة اليوم» بعد إنهاء الباب: %d من تسجيلات الدرس' % len(L['times']), None))
    return out


def chapter_live(ch):
    out, last = [], None
    for st in ch['steps']:
        t = st['t']
        if t in ('chapter', 'cover', 'end'):
            continue
        if t == last:
            out[-1][1] += 1
        else:
            out.append([t, 1])
        last = t
    lines = []
    for t, n in out:
        txt = STEP[t].replace(' (آخر الباب)', '')
        if t == 'rows':
            txt = 'البطاقات: قسم بعد قسم (%d)، لكل قسم قاعدتك وأمثلته بأزرارها وتسجيلاتها' % n
        elif n > 1:
            txt += ' (%d)' % n
        lines.append(txt)
    lines.append('الخلاصة، و«تمرّن»، والباب السابق والتالي')
    return lines


def p3_roles(p3):
    """التفخيم in the P3 preview: sid -> {role: (step index, codes, words)}."""
    out, pending, cur = {}, {}, None
    for k, st in enumerate(p3['steps']):
        if st['t'] in ('guess', 'worked'):
            pending[st['t']] = (k, [st['code']], [plain(st['word'])])
        elif st['t'] == 'rows':
            cur = re.sub(r'^MN-', '', next(a['code'] for it in st['items'] for a in it['acts'] if a.get('code')))[:4]
            out[cur] = dict(pending); pending = {}
        elif st['t'] == 'judge':
            out[cur][st['kind']] = (k, [c['code'] for c in st['items']], [plain(c['word']) for c in st['items']])
    return out


def main(site, outdir, book, shotdir):
    import pages, review
    os.makedirs(outdir, exist_ok=True)
    course = json.load(open(os.path.join(book, 'course.json'), encoding='utf-8'))
    mad = course['intro'][5]
    assert mad.startswith('والمد لغة'), mad[:20]
    terms = pages.terms(course)[0]
    live = load(site, 'lesson.html')
    pool = review.build(live, ORDER)[0]
    p3 = load(site)['tafkhim']
    tsecs, troles = sections(p3), p3_roles(p3)
    readers = {r['code']: r['reader'] for c in course['chapters'] for s in c['sections'] for r in s['recs']}
    left_out = [l.split('\t')[0] for l in open(os.path.join(book, 'clip-check.txt'), encoding='utf-8') if '\t' in l]
    shots = load_shots(shotdir)
    A = Ayat(book)
    report, ref = [], []
    for num, cid, ttl in FILES:
        B = Book(num)
        if cid == 'terms':
            head = 'كلمات مفتاحيّة · قبل أن تبدأ'
            B.add(cover_html(num, 'خريطة الدروس %s — كلمات مفتاحيّة' % num, ['كل مصطلح كما هو على الموقع الآن، بنصّك من المقدّمة (والأقواس الفارغة محذوفة).',
                  'سؤال لكِ: فقرة «والمد لغة...» ليست على الموقع بعد. هل تُضاف؟'], 0), head, True)
            B.add('<b class="h">كلمات مفتاحيّة: كما هي على الموقع الآن</b>', head, True)
            for j, c in enumerate(terms, 1):
                B.point(head, '<div class="rule"><b>%s</b>: %s</div>' % (c['name'], ' '.join(c['paras'])), 'لا ملاحظة.', 'terms-term%d' % j)
            B.point(head, '<div class="card stephd">%s وبعد التعريفات سؤال «ما المصطلح؟»: يظهر التعريف، ويختار المتعلّم المصطلح من ثلاثة (الحرف، حرف المدّ، همزة الوصل، الحركة). «زمن اللفظ» بلا سؤال، لأن تعريفه يذكر المصطلح نفسه.</div>' % LIVE,
                    'لا ملاحظة.', 'terms-question')
            B.point(head, '<b class="h">سؤال لكِ: هذه الفقرة من المقدّمة ليست على الموقع بعد</b><div class="rule">%s</div>' % re.sub(r'\s*\(\s*\)', '', mad).strip(),
                    'الفقرة منقولة (بين علامتي تنصيص) وطويلة. لم نضعها حتى تختاري. إن أُضيفت فمكانها بطاقة «حرف المدّ».', 'terms-mad')
            opts = ['تُضاف إلى بطاقة «حرف المدّ»', 'تبقى خارج الموقع', 'غير ذلك (اكتبيه في الملاحظة)']
            B.point(head, '<b class="h">خياركِ</b>' + ''.join('<div class="opt">%s%s</div>' % (B.box('terms-o%d' % j), o) for j, o in enumerate(opts)),
                    'لا توصية: القرار لكِ.', 'terms-options')
            B.add('<b class="h">تعديلكِ أو ملاحظتكِ على الصفحة كلها</b><div class="field big" data-f="%s-terms-note"></div>' % num, head)
            B.names.append('%s-terms-note' % num)
            name = 'كلمات مفتاحيّة'
            n_less = 0
        else:
            ch = live[cid]
            name = ch['title']
            lessons = chapter_lessons(cid, ch, course, pool)
            if cid == 'tafkhim':
                order = [s for s, _, _ in TAFKHIM]
                assert order == [L['sid'] for L in lessons]
                ops = {s: (o, opts) for s, o, opts in TAFKHIM}
            else:
                ops = OTHER
            n_less = len(lessons)
            head = 'باب «%s»' % name
            what = ['تقسيم الباب دروسًا قصيرة، درسًا لكل قسم من أقسام الكتاب (%d).' % n_less, 'عنوان كل درس، وقاعدته بنصّها من الكتاب.',
                    'كل مثال: آيته، ومن يقرؤه، ولقطته على الموقع.', 'خطوات كل درس: ما على الموقع اليوم، وما نقترحه.', 'رأينا وتوصيتنا في كل نقطة، وخياراتك.']
            B.add(cover_html(num, 'خريطة الدروس %s — %s' % (num, name), what, n_less), head, True)
            toc = ''.join('<div>الدرس %d: %s <code style="font-size:11px;color:#666;direction:ltr;display:inline-block">%s</code></div>' % (j, L['title'], L['sid']) for j, L in enumerate(lessons, 1))
            lv = ''.join('<div>%s %s</div>' % (LIVE, x) for x in chapter_live(ch))
            B.add('<b class="h">الباب على الموقع اليوم: صفحة واحدة بهذه الخطوات بالترتيب</b><div class="stephd">%s</div><b class="h" style="margin-top:10px">الدروس المقترحة (%d)</b><div class="toc">%s</div>' % (lv, n_less, toc), head, True)
            B.add('<b class="h">تعديلكِ أو ملاحظتكِ على الباب كله</b><div class="field big" data-f="%s-chapter-note"></div>' % num, head)
            B.names.append('%s-chapter-note' % num)

            def cards(L, cid=cid):
                if L['rows']:
                    return [{'word': plain(it['word']), 'ay': it.get('ay'), 'shot': ('lesson.html', cid, k, li),
                             'clips': [(a['code'], a['label'], a.get('cap', '')) for a in it['acts'] if a.get('code')]} for k, li, it in L['items']]
                by = {}
                for c, w in L['cards']:
                    by.setdefault(w, []).append(c)
                return [{'word': w, 'shot': ('lesson.html', cid) + L['at'][cs[0]], 'clips': [(c, MODE.get(c[-1], ''), '') for c in dict.fromkeys(cs)]} for w, cs in by.items()]

            def roles(L, cid=cid):
                if cid == 'tafkhim':
                    r = troles.get(L['sid'], {})
                    return {'guess': r.get('guess', r.get('worked', (0, [], [])))[1], 'look': r.get('look', (0, [], []))[1], 'alone': r.get('alone', (0, [], []))[1]}
                return L.get('roles', {})

            def prop(L, cid=cid):
                if cid != 'tafkhim':
                    return [(a, b, None) for a, b in L['prop']]
                r, out = troles.get(L['sid'], {}), []
                ws = lambda x: '، '.join('<span class="q">%s</span>' % w for w in x[2])
                if 'guess' in r:
                    out.append(('خمّن أولًا', '«تُفخّم أم تُرقّق؟» على %s، بلا أحمر ولا نتيجة؛ الجواب بعد القاعدة' % ws(r['guess']), ('lesson-p3.html', 'tafkhim', r['guess'][0], 0)))
                if 'worked' in r:
                    out.append(('مثال محلول', 'المثال نفسه %s: الضغطة الأولى تُظهر الحرف بالأحمر، والثانية قاعدتك بنصّها والجواب' % ws(r['worked']), ('lesson-p3.html', 'tafkhim', r['worked'][0], 0)))
                if 'look' in r:
                    out.append(('انظر هنا', 'السؤال نفسه على %s، والحرف أحمر' % ws(r['look']), ('lesson-p3.html', 'tafkhim', r['look'][0], 0)))
                if 'alone' in r:
                    out.append(('وحدك', 'السؤال نفسه على %s كما في المصحف (بلا أحمر)، ثم «مثال آخر» من بقية الأمثلة' % ws(r['alone']), ('lesson-p3.html', 'tafkhim', r['alone'][0], 0)))
                return out

            ctx = {'cards': cards, 'roles': roles, 'prop': prop, 'live': lambda L, cid=cid: live_items(L, cid), 'left_out': left_out,
                   'shots': shots, 'ayat': A, 'readers': readers}
            for k, L in enumerate(lessons, 1):
                if cid == 'tafkhim':
                    L = dict(L, title=tsecs[L['sid']]['tag'])
                o, opts = ops[L['sid']]
                lesson_points(B, name, k, n_less, L, o, opts, ctx)
                ref.append({'file': num, 'chapter': cid, 'lesson': k, 'sections': [x for x, v in MERGE.items() if v == L['sid']] or [L['sid']],
                            'rule': ('book_chapters.RULES[%r]' % L['sid']) if L['rows'] else ['course.json %s rule[%d]' % (a, b) for a, b, _ in HAND[L['sid']]],
                            'codes': list(dict.fromkeys(c for c, _ in L['cards'])), 'steps_live': [t for t, _, _ in L['live']],
                            'steps_proposed': [a for a, _, _ in prop(L)], 'verdict': L['sid'] in VERDICT, 'no_usable_example': L['sid'] in NONE})
        path = os.path.join(outdir, 'map-%s-%s.pdf' % (num, cid))
        r = render(B, path)
        r.update(num=num, cid=cid, title='خريطة الدروس %s — %s' % (num, name), path=path, lessons=n_less, fields=B.names)
        report.append(r)
        print('%s %-8s %3d pages %3d options in %2d one-choice groups %4d text fields %6.1f MB  set smaller: %s' % (num, cid, r['pages'], r['boxes'], r['groups'], r['text'], r['bytes'] / 1e6, r['dense']))
    json.dump({'status': 'proposal, for the author (6 Dec 2026): ten files, every point with our view and her field', 'order': ORDER,
               'files': [{k: r[k] for k in ('num', 'cid', 'title', 'pages', 'boxes', 'groups', 'text', 'lessons', 'fields')} for r in report], 'lessons': ref},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lesson_map.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump([{k: r[k] for k in ('num', 'cid', 'title', 'path', 'pages', 'boxes', 'groups', 'text', 'bytes')} for r in report], open(os.path.join(outdir, 'report.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(*sys.argv[1:5])
