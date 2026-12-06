"""P4 (batch 2): the lesson map of the whole book, for the author's approval, as a PDF she can fill in.

usage: python3 -I site3/lesson_map.py <dir with the built lesson.html and lesson-p3.html> <pdf path> <book dir>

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
    ('TR-A', 'هذا القسم أطول أقسام الباب: ١٩ مثالًا لأربعة حروف. أقترح أن يبقى درسًا واحدًا لأن القاعدة واحدة للحروف الأربعة.',
     ['يبقى درسًا واحدًا', 'يُقسم درسين: (ص، ض) ثم (ط، ظ)']),
    ('TR-B', 'أقترح درسًا مستقلًّا لحالات التفخيم الأربع في (ق، غ، خ).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي «تفخيم نسبي»']),
    ('TR-C', 'درس قصير بالمثال المحلول وحده، بلا أسئلة، لأن الكتاب لا يسأل عن «تفخيم نسبي» حكمًا ثالثًا (قرار د. أيمن).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-D', 'أقترح درسًا مستقلًّا: (ر) تُفخّم وصلًا بالفتحة والضمة، وفوقها سكون بعد مفتوح أو مضموم أو همزة الوصل.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (رۡ قبل ص، ط، ق)']),
    ('TR-E', 'قاعدة قصيرة بأربعة أمثلة. أقترح أن تبقى درسًا مستقلًّا لأن شرطها (اتصال ص، ط، ق) يختلف عن الدرس السابق.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-F', 'أقترح درسًا مستقلًّا للوقف على (ر) بالتسكين بعد مفتوح أو مضموم أو ألف أو واو.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع درس «ر: تُفخّم»']),
    ('TR-G', 'أقترح درسًا مستقلًّا لترقيق (ر). فيه ثلاثة أمثلة مسجّلة فقط، فيتكرّر مثال «خمّن» في سؤال «وحدك».',
     ['يبقى درسًا مستقلًّا', 'تُضاف أمثلة من الكتاب لها تسجيل']),
    ('TR-H', 'ثلاثة أمثلة: الحكم فيها بحركة الحرف قبل الساكن. أقترح أن يبقى درسًا مستقلًّا قبل حالات رواية حفص.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (حالات رواية حفص)']),
    ('TR-I', 'ثمانية أمثلة مختلفة الحكم. مثال «فِرۡقٖ» (تفخم أو ترقق) لا يدخل الأسئلة لأن حكمه ليس واحدًا.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: ما يُفخّم، ثم ما يُرقّق']),
    ('TR-J', 'أقترح درسًا مستقلًّا للام في لفظ الجلالة: تُفخّم في خمس حالات وتُرقّق في حالتين.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: التفخيم، ثم الترقيق']),
    ('TR-K', 'أقترح درسًا مستقلًّا. ويمكن أن يأتي بعد الدرس الأول (ص، ض، ط، ظ) ليقابل ما يُفخّم دائمًا بما يُرقّق دائمًا.',
     ['يبقى في مكانه', 'يُنقل بعد الدرس الأول']),
    ('TR-L', 'هذه القاعدة عن الرسم لا عن التفخيم، فليس فيها سؤال «تُفخّم أم تُرقّق؟». أقترح أن تبقى آخر الباب.',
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
# no usable example: no steps are proposed, and the page says why
NONE = {
    'MD-H': 'لا مثال صالح للخطوات: الكلمة واحدة في رواية حفص كما تقول القاعدة، وعلى الموقع بطاقتها وحدها بصوت المنشاوي (MN-MD-H-01-W). فلا «خمّن» ولا «انظر هنا» ولا «وحدك».',
    'L6-I': 'لا مثال صالح للخطوات: تسجيلا «ابدأ» للمثالين (L6-I-01-B، L6-I-02-B) لم يجتازا فحص الكلام (سُمع فيهما غير الكلمة)، فليس على الموقع إلا «صِل». ودرس الابتداء لا يقوم بلا تسجيل «ابدأ».',
}

# the other chapters, one lesson per section: Claude's opinion and the options (our own words, in her terms)
OTHER = {
    'L2-A': ('الباب قاعدة واحدة بحالتين (وصلًا، وقفًا)، فأقترح أن يبقى درسًا واحدًا. على الموقع اليوم سطر «رسمًا» وحده من القاعدة؛ وأقترح أن تظهر معه فقرتا «وصلًا» و«وقفًا» بنصّهما (من بنود المراجعة الثالثة المفتوحة).',
             ['يبقى درسًا واحدًا', 'يُقسم درسين: وصلًا، ثم وقفًا']),
    'L3-A': ('أقترح أن يصير الباب درسين: المهتزّة ثم الثابتة. سؤال «يهتزّ أم يثبت؟» موجود اليوم في آخر الباب للنوعين معًا؛ وفي الدرسين يأتي على أمثلة كل درس.',
             ['درس مستقل للمهتزّة', 'يبقى الباب درسًا واحدًا كما هو اليوم']),
    'L3-B': ('في الدرس الثاني يأتي «انظر هنا» بمثال يثبت ومثال يهتزّ من الدرس الأول، فيقارن المتعلّم بين النوعين.',
             ['درس مستقل للثابتة', 'يُدمج مع الدرس السابق']),
    'L3-C': ('أقترح درسًا مستقلًّا: الحرف المشدّد حرفان، الأول ساكن والثاني متحرك. سؤال «أيّها قرأت؟» على أمثلته موجود اليوم في آخر الباب؛ وأقترح أن يأتي بعد أمثلته مباشرة.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس (نّ، مّ)']),
    'L3-D': ('أقترح درسًا مستقلًّا لأن زمن الحرف الأول هنا حركتان، لا «حركة + بعض حركة». فيه ١١ مثالًا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-A': ('أكبر أقسام الباب (١٦ مثالًا). أقترح درسًا مستقلًّا، و«وقفًا» (تُلفظ بالتّسكين) يأتي في المثال المحلول نفسه.',
             ['يبقى درسًا واحدًا', 'يُقسم: وصلًا، ثم وقفًا']),
    'L4-B': ('استثناء الحالة الأولى. أقترح درسًا قصيرًا بعدها مباشرة: الحكم واحد (لا تُلفظ)، والفرق في لفظ الواو والياء.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-C': ('هنا يتغيّر الحكم: تُلفظ ن المعرّاة بزمن حركتين. أقترح أن يأتي «انظر هنا» بمثال من هذا الدرس ومثال من الحالة الأولى، ليقارن المتعلّم.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الميم المعرّاة']),
    'L4-D': ('ثلاثة أمثلة فقط. أقترح أن يبقى درسًا قصيرًا، أو يُدمج مع درس النون المعرّاة لأن الزمن واحد (حركتان).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L4-E': ('أربعة أمثلة في الكتاب، اثنان منها مسجّلان: تُلفظ طـ بالتّسكين دون اهتزاز. أقترح درسًا قصيرًا آخر الباب.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس آخر: ____']),
    'L5-A': ('أول دروس الباب، وفيه تعريف التنوين المتتابع «رسمًا». أقترح أن يبقى التعريف في رأس هذا الدرس، ثم أمثلته.',
             ['يبقى درسًا مستقلًّا', 'يُفصل التعريف في درس قصير قبله']),
    'L5-B': ('أقترح درسًا مستقلًّا: الواو والياء بعد التنوين المتتابع.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L5-C': ('أقترح درسًا مستقلًّا: يليه متحرك دون تشديد، وزمن ن التنوين حركتان.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L5-D': ('أقترح درسًا مستقلًّا للتنوين مع (م) يليه البا، وفيه تعريفه «رسمًا».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس آخر: ____']),
    'L5-E': ('أول درسي التنوين المتراكب، وفيه تعريفه «رسمًا». أقترح أن يبقى درسًا مستقلًّا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي']),
    'L5-F': ('أقترح درسًا مستقلًّا: يليه همزة الوصل، فتُلفظ ن التنوين بالكسرة وصلًا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-A': ('أول دروس الباب: الأصوات المدّيّة الخالية من الإشارات بزمن حركتين. السؤال المناسب هنا «كم زمن لفظ الأحمر؟» بالخرز. تعليق بطاقاته اليوم لا يذكر الزمن، فلا تدخل «مراجعة اليوم»؛ وأقترح أن يُؤخذ الجواب من قاعدتك.',
             ['يبقى درسًا مستقلًّا', 'يُقسم: وصلًا، ثم وقفًا']),
    'MD-B': ('مثالان. أقترح أن تأتي الصلة الكبرى بعده مباشرة، كما طلبتِ في المراجعة الثالثة، ويبقيا درسين.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (الصلة الكبرى)']),
    'MD-J': ('مثالان، بعد الصلة الصغرى كما طلبتِ. الفرق بينهما في الزمن (حركتان، ٤ حركات)، فأقترح سؤال الزمن بالخرز.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-C': ('الحكم هنا للوقف: ٢ أو ٤ أو ٦ حركات جوازًا، فلا جواب واحد لسؤال الزمن على «قِف». أقترح سؤال الزمن على «صِل» وحده (حركتان)، و«أيّها قرأت؟».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (واو أو يا ساكنتان)']),
    'MD-D': ('مثل الدرس السابق: الوقف ٢ أو ٤ أو ٦ حركات جوازًا، فسؤال الزمن على «صِل» وحده. أقترح أن يُدمجا، أو يبقيا متتاليين.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-E': ('الحكم واضح: لا تُلفظ وصلًا بهمزة الوصل، وتُلفظ وقفًا بزمن حركتين. أقترح خطوات «خمّن أولًا» و«انظر هنا» على الوصل.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الصفر المستدير']),
    'MD-F': ('ثمانية أمثلة في الكتاب، ستة منها مسجّلة، والحكم واحد: لا تُلفظ وصلًا أو وقفًا. أقترح درسًا مستقلًّا.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الصفر المستطيل']),
    'MD-G': ('مثالان: لا تُلفظ الألف وصلًا، وتُلفظ وقفًا بزمن حركتين. لقلّة الأمثلة يتكرّر مثال «خمّن» في «وحدك».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-H': ('أقترح أن تبقى بطاقة واحدة بلا أسئلة، أو تُضمّ إلى درس قريب.',
             ['تبقى بطاقة في درس الصفر المستطيل', 'تبقى درسًا مستقلًّا من بطاقة واحدة']),
    'MD-I': ('أربع حركات، في ثمانية أمثلة من حالات مختلفة. أقترح سؤال «كم زمن لفظ الأحمر؟» بالخرز في الدرس.',
             ['يبقى درسًا واحدًا', 'يُقسم حسب الحالات']),
    'MD-K': ('ست حركات وسط الكلمة. أقترح سؤال الزمن ليفرّق المتعلّم بينه وبين الدرس السابق (٤ حركات).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'MD-L': ('ست حركات. ثلاثة أمثلة في الكتاب، اثنان منها مسجّلان بصوت المنشاوي. وفي المراجعة الثالثة بند مفتوح عن كتابة الحروف في الجواب.',
             ['يبقى آخر الباب', 'يُنقل إلى مكان آخر: ____']),
    'WS-A': ('على الموقع اليوم: الإشارات الخمس، ثم كل إشارة في آيتها، ثم سؤال «ماذا تفعل عند الإشارة الحمراء؟». أقترح أن يبقى درسًا واحدًا، لأن الإشارات تُفهم بالمقارنة بينها.',
             ['يبقى درسًا واحدًا', 'يُقسم درسين: ثلاث إشارات، ثم إشارتان']),
    'WS-B': ('على الموقع موضع واحد من مواضع السّكت الخمسة؛ وبطاقات المواضع الأربعة الأخرى من بنود المراجعة الثالثة المفتوحة. أقترح سؤال «اسمع: وصلت أم وقفت؟» على تسجيلات السّكت.',
             ['يبقى درسًا مستقلًّا بالمواضع الخمسة', 'يبقى بموضع واحد كما اليوم']),
    'L6-A': ('ثلاثة أمثلة بتسجيل «ابدأ». درس قصير يفتح الباب.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي']),
    'L6-B': ('ست بطاقات. وفي المراجعة الثالثة بند مفتوح على مثالين (L6-B-04، L6-B-05): الكتاب يبدأ بحرف، وتسجيلك يبدأ بالحرف الذي قبله.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-C': ('ثلاثة أمثلة: الابتداء بالحرف المتحرك من المشدّد. درس قصير.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-D': ('أول دروس همزة الوصل: «أل التعريف»، وفيه تعريف همزة الوصل «رسمًا». أقترح أن يبقى التعريف في رأسه.',
             ['يبقى درسًا مستقلًّا', 'يُفصل التعريف في درس قصير قبله']),
    'L6-E': ('٢١ مثالًا للأسماء السبعة، أطول أقسام الباب. أقترح أن يُعرض مثال لكل اسم، والباقي تحت «أمثلة أخرى».',
             ['يبقى بأمثلته كلها', 'مثال لكل اسم، والباقي تحت «أمثلة أخرى»']),
    'L6-F': ('الأفعال الأربعة: «صِل» (همزة الوصل لا تُلفظ) و«ابدأ». سؤال «أيّها قرأت؟» موجود اليوم في آخر الباب على مثالين منه.',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع درس الأسماء السبعة']),
    'L6-G': ('الحكم بحركة الحرف الذي يلي الساكن. أقترح خطوات «خمّن أولًا» و«انظر هنا» على «ابدأ».',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (بعده ضمة)']),
    'L6-H': ('يقابل الدرس السابق: «انظر هنا» بمثال منه (همزة + ضمة) ومثال من الدرس السابق (همزة + كسرة).',
             ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    'L6-I': ('أقترح أن يُسجّل «ابدأ» للمثالين من جديد، ثم يُبنى الدرس.',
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
            secs[sid] = {'sid': sid, 'cards': [], 'nocl': [], 'live': [], 'rows': None}
            order.append(sid)
        return secs[sid]

    shared = []   # steps without codes: they belong to every lesson of the chapter
    for st in ch['steps']:
        t = st['t']
        if t in ('chapter', 'cover', 'end'):
            continue
        if t == 'rows':
            pairs = step_codes(st)
            s = sec(sid_of(pairs[0][0]))
            s['rows'] = st
            s['cards'] += pairs
            s['nocl'] += [plain(it['word']) for it in st['items'] if not any(a.get('code') for a in it['acts'])]
            s['live'].append((t, len(st['items']), []))
            continue
        if t in ('learn', 'letters'):
            shared.append(t)
            continue
        if t in ('mq', 'marks'):
            sec('WS-A')['live'].append((t, len(st.get('items') or st.get('marks') or []), []))
            continue
        pairs = step_codes(st)
        by = {}
        for c, w in pairs:
            by.setdefault(sid_of(c), []).append((c, w))
        for sid, ps in by.items():
            s = sec(sid)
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
        s.update(title=title, quote=quote, times=times)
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


CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Readex Pro',sans-serif;color:#2B2118;background:#fff}
.page{width:794px;height:1123px;padding:48px 52px;position:relative;overflow:hidden;page-break-after:always;direction:rtl}
.q{font-family:'Amiri Quran',serif;font-size:1.25em;line-height:1.9}
h1{font-size:26px;margin:0 0 6px;color:#2E2A1A}
h2{font-size:20px;margin:0 0 4px;color:#2E2A1A}
.n{color:#8A6416;font-size:14px;font-weight:600}
.sec{margin:12px 0 0}
.sec b.h{display:block;font-size:13px;color:#8A6416;margin-bottom:4px}
.rule{background:#FBF3E2;border-right:4px solid #C9A24A;padding:8px 12px;font-size:14px;line-height:1.9}
.cards{font-size:13px;columns:2;column-gap:20px}
.cards div{break-inside:avoid;display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #eee}
.cards code{font-size:11px;color:#666;direction:ltr}
.mine{background:#F3F6F0;border:1px dashed #9BB08A;padding:8px 12px;font-size:13.5px;line-height:1.8}
.opt{display:flex;align-items:center;gap:10px;font-size:14px;margin:6px 0}
.box{width:16px;height:16px;border:1.5px solid #2B2118;border-radius:3px;flex:none}
.field{border:1px solid #bbb;border-radius:6px;background:#fcfcfc}
.small{font-size:12px;color:#666}
.roles div{font-size:13px;display:flex;gap:8px;align-items:baseline}
.roles span.l{color:#8A6416;min-width:170px}
.steps div{font-size:12.5px;line-height:1.7;display:flex;gap:8px;align-items:baseline;margin:2px 0}
.chip{flex:none;font-size:10.5px;border-radius:9px;padding:0 8px;line-height:18px;min-width:92px;text-align:center}
.chip.live{background:#E4EFE0;color:#2F5A2A}
.chip.prop{background:#F6E7C8;color:#7A5410}
.steps span.l{flex:none;color:#8A6416;min-width:84px;font-weight:600}
.warn{background:#FFF8E6;border:1.5px solid #C9A24A;border-radius:6px;padding:8px 12px;font-size:13.5px;line-height:1.8;margin-top:10px}
.toc{font-size:13.5px;line-height:1.9;columns:2;column-gap:24px}
.toc div{break-inside:avoid}
.dense .rule{font-size:12.5px;line-height:1.75;padding:6px 10px}
.dense .cards{font-size:12px}
.dense .sec{margin-top:8px}
.dense .mine{font-size:12.5px;line-height:1.65}
.dense .opt{margin:3px 0;font-size:13px}
.denser .rule{font-size:11.5px;line-height:1.6}
.denser .cards{font-size:11px;columns:3}
.denser .q{line-height:1.6}
.denser .steps div{font-size:11.5px;line-height:1.5}
"""
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@400;600;700&family=Amiri+Quran&display=swap" rel="stylesheet">'
LIVE = '<span class="chip live">على الموقع اليوم</span>'
PROP = '<span class="chip prop">مقترح</span>'


def cover(chs, n_lessons):
    parts = ''.join('<div>%d. %s (%d)</div>' % (k, t, n) for k, (t, n) in enumerate(chs, 1))
    return f"""<div class="page"><div class="n">السنية في التلاوة العملية · خريطة الدروس</div>
<h1>خريطة الدروس للمراجعة: الأبواب كلها</h1>
<p style="font-size:15px;line-height:2">في هذا الملف: صفحة «كلمات مفتاحيّة»، ثم الأبواب التسعة بترتيب الكتاب، لكل باب جزء: صفحة للباب، ثم صفحة لكل درس. فتراجعينه مرة واحدة.</p>
<p style="font-size:15px;line-height:2">نقترح أن يُقسم كل باب على الموقع دروسًا قصيرة، لكل درس قسم واحد من أقسام الكتاب (قاعدة واحدة من قواعدك)، فيتوقف المتعلّم بعد درس ويعود إلى ما يليه.
لا يُقسم شيء قبل موافقتك على هذه الخريطة.</p>
<p style="font-size:15px;line-height:2">في صفحة كل درس: عنوانه، وقاعدته بنصّها من الكتاب، والأمثلة التي يستعملها (برموز قائمة القارئة)، وخطواته: ما هو <b>على الموقع اليوم</b>، وما هو <b>مقترح</b>.
وتحتها رأينا واقتراحنا، وخيارات تضعين عليها علامة، ومكان لعنوان آخر ولتعديلك.</p>
<p style="font-size:15px;line-height:2">الحقول قابلة للكتابة في برامج قراءة PDF (مثل Adobe Acrobat Reader، أو «المعاينة» على Mac). ويمكن أيضًا طباعتها والكتابة عليها.</p>
<div class="sec"><b class="h">الأبواب (وعدد الدروس المقترحة: {n_lessons})</b><div class="toc">{parts}</div></div>
<div class="sec"><b class="h">ملاحظات عامة على الخريطة</b><div class="field" data-f="general" data-fill="1" style="height:120px"></div></div>
</div>"""


def part_page(k, cid, title, lessons, live_steps):
    rows = ''.join('<div>الدرس %d: %s <code style="font-size:11px;color:#666;direction:ltr;display:inline-block">%s</code></div>' % (j, L['title'], L['sid']) for j, L in enumerate(lessons, 1))
    live = ''.join('<div>%s<span>%s</span></div>' % (LIVE, x) for x in live_steps)
    return f"""<div class="page"><div class="n">الجزء {k} من {len(ORDER)} · الباب</div>
<h1>{title}</h1>
<div class="sec"><b class="h">الباب على الموقع اليوم: صفحة واحدة بهذه الخطوات بالترتيب</b><div class="steps">{live}</div></div>
<div class="sec"><b class="h">الدروس المقترحة ({len(lessons)}): درس لكل قسم من أقسام الباب في الكتاب</b><div class="toc" style="columns:1">{rows}</div></div>
<div class="sec"><b class="h">تعديلكِ أو ملاحظتكِ على الباب كله</b><div class="field" data-f="part-{cid}-note" data-fill="1" style="height:60px"></div></div>
</div>"""


def live_lines(s):
    agg = {}   # one line per kind of step: join and stop alternate on the page, shake repeats
    for t, n, ws in s['live']:
        a = agg.setdefault(t, [t, 0, []])
        a[1] += n
        a[2] += ws
    out = []
    for t, n, ws in agg.values():
        txt = STEP[t]
        if t in ('hear', 'listen', 'pick', 'verdict', 'mq', 'shake', 'say') and n:
            ex = '، '.join('<span class="q">%s</span>' % w for w in dict.fromkeys(ws) if w)[:2000]
            txt += ': %d %s' % (n, 'سؤال' if t != 'say' and t != 'shake' else 'مثال') + (' (%s)' % ex if ex else '')
        elif t in ('join', 'stop', 'mark', 'sakt'):
            txt += ' (%d)' % n
        out.append(txt)
    if s.get('times'):
        out.append('«كم زمن لفظ الأحمر؟» بالخرز، في «مراجعة اليوم» بعد إنهاء الباب: %d من تسجيلات الدرس' % len(s['times']))
    return out


def lesson_page(ch_title, k, n, L, opinion, opts):
    sid = L['sid']
    cards = ''.join(f'<div><span class="q">{w}</span><code>{c}</code></div>' for c, w in dict.fromkeys(L['cards']))
    nocl = (f'<div class="small">وأمثلة من الكتاب بلا تسجيل: <span class="q">{"، ".join(L["nocl"])}</span></div>' if L['nocl'] else '')
    steps = ''.join('<div>%s<span>%s</span></div>' % (LIVE, x) for x in live_lines(L))
    steps += ''.join('<div>%s<span class="l">%s</span><span>%s</span></div>' % (PROP, a, b) for a, b in L['prop'])
    if not L['prop'] and sid not in NONE:
        steps += '<div>%s<span>لا خطوة جديدة مقترحة: خطوات الباب كلها في هذا الدرس</span></div>' % PROP
    warn = f'<div class="warn">{NONE[sid]}</div>' if sid in NONE else ''
    opt = ''.join(f'<div class="opt"><span class="box" data-c="{sid}-o{j}"></span>{q(o)}</div>' for j, o in enumerate(opts + ['غير ذلك (اكتبيه في التعديل)']))
    return f"""<div class="page"><div class="n">باب «{ch_title}» · الدرس {k} من {n} · <span style="direction:ltr;display:inline-block">{sid}</span></div>
<h2>{L['title']}</h2>
<div class="sec"><b class="h">القاعدة بنصّها من الكتاب</b><div class="rule">{'<br>'.join(L['quote'])}</div></div>
<div class="sec"><b class="h">الأمثلة المسجّلة (الأمثلة: {len(dict.fromkeys(w for _, w in L['cards']))} · التسجيلات: {len(dict.fromkeys(c for c, _ in L['cards']))})</b><div class="cards">{cards}</div>{nocl}</div>
<div class="sec steps"><b class="h">خطوات الدرس</b>{steps}</div>{warn}
<div class="sec"><b class="h">رأينا ومقترحنا</b><div class="mine">{q(opinion)}</div></div>
<div class="sec"><b class="h">خياركِ</b>{opt}</div>
<div class="sec"><b class="h">عنوان آخر للدرس (إن أردتِ)</b><div class="field" data-f="{sid}-title" style="height:34px"></div></div>
<div class="sec"><b class="h">تعديلكِ أو ملاحظتكِ</b><div class="field" data-f="{sid}-note" data-fill="1" style="height:60px"></div></div>
</div>"""


def tafkhim_pages(ch, secs, today):
    """The التفخيم lessons as on 5 Dec, with one block added: what is on the site today."""
    pages = []
    for k, (sid, opinion, opts) in enumerate(TAFKHIM, 1):
        s = secs[sid]
        cards = ''.join(f'<div><span class="q">{w}</span><code>{c}</code></div>' for c, w in s['cards'])
        nocl = (f'<div class="small">وأمثلة من الكتاب بلا تسجيل: <span class="q">{"، ".join(s["nocl"])}</span></div>' if s['nocl'] else '')
        r = s['roles']
        roles = ''
        if 'guess' in r:
            roles += f'<div><span class="l">{ROLE["guess"] if "look" in r else "المثال المحلول"}</span><span class="q">{r["guess"][1]}</span></div>'
        if 'look' in r:
            roles += f'<div><span class="l">{ROLE["look"]}</span><span class="q">{"، ".join(w for _, w in r["look"])}</span></div>'
        if 'alone' in r:
            roles += f'<div><span class="l">{ROLE["alone"]}</span><span class="q">{r["alone"][0][1]}</span><span class="small">ثم «مثال آخر» من بقية الأمثلة</span></div>'
        roles = roles or '<div class="small">لا أسئلة في هذا الدرس.</div>'
        now = ''.join('<div>%s<span>%s</span></div>' % (LIVE, x) for x in live_lines(today[sid]))
        now += '<div>%s<span>أدوار الأمثلة أدناه: في صفحة معاينة غير مربوطة (lesson-p3.html)، لا في الباب الذي يراه المتعلّم</span></div>' % PROP
        opt = ''.join(f'<div class="opt"><span class="box" data-c="{sid}-o{j}"></span>{q(o)}</div>' for j, o in enumerate(opts + ['غير ذلك (اكتبيه في التعديل)']))
        pages.append(f"""<div class="page"><div class="n">باب «{ch['title']}» · الدرس {k} من {len(TAFKHIM)} · <span style="direction:ltr;display:inline-block">{sid}</span></div>
<h2>{s['tag']}</h2>
<div class="sec"><b class="h">القاعدة بنصّها من الكتاب</b><div class="rule">{'<br>'.join(s['quote'])}</div></div>
<div class="sec"><b class="h">الأمثلة المسجّلة ({len(s['cards'])})</b><div class="cards">{cards}</div>{nocl}</div>
<div class="sec steps"><b class="h">على الموقع اليوم</b>{now}</div>
<div class="sec roles"><b class="h">أدوار الأمثلة في الدرس</b>{roles}</div>
<div class="sec"><b class="h">رأينا ومقترحنا</b><div class="mine">{q(opinion)}</div></div>
<div class="sec"><b class="h">خياركِ</b>{opt}</div>
<div class="sec"><b class="h">عنوان آخر للدرس (إن أردتِ)</b><div class="field" data-f="{sid}-title" style="height:34px"></div></div>
<div class="sec" style="flex:1"><b class="h">تعديلكِ أو ملاحظتكِ</b><div class="field" data-f="{sid}-note" data-fill="1" style="height:60px"></div></div>
</div>""")
    return pages


def terms_page(t):
    """The key-terms page as on the site (terms.html), and the question Dr. Ayman left to her: «المد لغة...» (5 Dec)."""
    cards, mad = t
    rows = ''.join(f'<div style="margin-bottom:6px"><b>{c["name"]}</b>: {" ".join(c["paras"])}</div>' for c in cards)
    opts = ['تُضاف إلى بطاقة «حرف المدّ»', 'تبقى خارج الموقع', 'غير ذلك (اكتبيه في التعديل)']
    opt = ''.join(f'<div class="opt"><span class="box" data-c="terms-o{j}"></span>{o}</div>' for j, o in enumerate(opts))
    return f"""<div class="page"><div class="n">قبل أن تبدأ · رابط في الفهرس</div>
<h2>كلمات مفتاحيّة</h2>
<div class="sec"><b class="h">كما هي على الموقع الآن (بنصّك من المقدّمة، والأقواس الفارغة محذوفة)</b><div class="rule" style="font-size:12.5px;line-height:1.85">{rows}</div>
<div class="small">وبعدها سؤال «ما المصطلح؟»: يظهر التعريف، ويختار المتعلّم المصطلح من ثلاثة (الحرف، حرف المدّ، همزة الوصل، الحركة).</div></div>
<div class="sec"><b class="h">سؤال لكِ: هذه الفقرة من المقدّمة ليست على الموقع بعد</b><div class="rule">{mad}</div></div>
<div class="sec"><b class="h">رأينا ومقترحنا</b><div class="mine">الفقرة منقولة (بين علامتي تنصيص) وطويلة. لم نضعها حتى تختاري. إن أُضيفت فمكانها بطاقة «حرف المدّ».</div></div>
<div class="sec"><b class="h">خياركِ</b>{opt}</div>
<div class="sec"><b class="h">تعديلكِ أو ملاحظتكِ على الصفحة</b><div class="field" data-f="terms-note" data-fill="1" style="height:60px"></div></div>
</div>"""


def chapter_live(ch):
    """The live chapter's steps in order, one line per kind (consecutive steps of one kind counted together)."""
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


def main(out, pdf, book):
    import pages, review
    course = json.load(open(os.path.join(book, 'course.json'), encoding='utf-8'))
    mad = course['intro'][5]
    assert mad.startswith('والمد لغة'), mad[:20]
    terms = (pages.terms(course)[0], re.sub(r'\s*\(\s*\)', '', mad).strip())
    live = load(out, 'lesson.html')
    pool = review.build(live, ORDER)[0]
    p3 = load(out)['tafkhim']
    tsecs = sections(p3)
    html, ref, chs, total, n_none = [], [], [], 0, []
    parts = []
    for cid in ORDER:
        ch = live[cid]
        today = {L['sid']: L for L in chapter_lessons(cid, ch, course, pool)}
        if cid == 'tafkhim':
            assert [s for s, _, _ in TAFKHIM] == list(today), list(today)
            lessons = [dict(today[sid], title=tsecs[sid]['tag']) for sid, _, _ in TAFKHIM]
            body = tafkhim_pages(ch, tsecs, today)
            for k, (sid, _, _) in enumerate(TAFKHIM, 1):
                s = tsecs[sid]
                ref.append({'chapter': cid, 'lesson': k, 'sections': [sid], 'rule': 'book_chapters.RULES[%r]' % sid,
                            'codes': [c for c, _ in s['cards']], 'steps_live': [t for t, _, _ in today[sid]['live']] + (['review:time'] if today[sid]['times'] else []),
                            'steps_proposed': {k2: ([c for c, _ in v] if isinstance(v, list) else v[0]) for k2, v in s['roles'].items()}})
        else:
            lessons = list(today.values())
            missing = [L['sid'] for L in lessons if L['sid'] not in OTHER]
            assert not missing, missing
            body = []
            for k, L in enumerate(lessons, 1):
                op, opts = OTHER[L['sid']]
                body.append(lesson_page(ch['title'], k, len(lessons), L, op, opts))
                if L['sid'] in NONE:
                    n_none.append(L['sid'])
                ref.append({'chapter': cid, 'lesson': k, 'sections': [x for x, v in MERGE.items() if v == L['sid']] or [L['sid']],
                            'rule': ('book_chapters.RULES[%r]' % L['sid']) if L['rows'] else ['course.json %s rule[%d]' % (a, b) for a, b, _ in HAND[L['sid']]],
                            'codes': list(dict.fromkeys(c for c, _ in L['cards'])),
                            'steps_live': [t for t, _, _ in L['live']] + (['review:time'] if L['times'] else []),
                            'steps_proposed': [a for a, _ in L['prop']] + (['none: ' + L['sid']] if L['sid'] in NONE else []),
                            'verdict': L['sid'] in VERDICT})
        chs.append((ch['title'], len(lessons)))
        total += len(lessons)
        parts.append([part_page(len(chs), cid, ch['title'], lessons, chapter_live(ch))] + body)
    html = [cover(chs, total), terms_page(terms)] + [p for part in parts for p in part]
    json.dump({'status': 'proposal, for the author (6 Dec 2026): all nine chapters', 'order': ORDER, 'lessons': ref,
               'no_usable_example': n_none},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lesson_map.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    src = os.path.join(os.path.dirname(os.path.abspath(pdf)), 'lesson-map.html')
    # the open double damma: the built pages carry U+065E for the site's KFGQPC font; Amiri Quran draws it only as U+08F1,
    # the same mark (HANDOFF, lesson 6; type_preview.retype does the reverse)
    body = ''.join(html).replace('\u065e', '\u08f1')
    # a mark alone (after a bracket, a space or a tag) is drawn on a tatweel, as on marks.html; ۥ ۦ are letters and need none
    body = re.sub('(?<=[(\\s>])([\u064B-\u065F\u0670\u06D6-\u06E4\u06E7-\u06ED\u08F0-\u08F2]+)', '\u0640\\1', body)
    open(src, 'w', encoding='utf-8').write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>{body}</body></html>')
    # Chromium draws the Arabic and the Quranic text; the node Playwright that comes with it prints the PDF and the field boxes.
    # A page that overflows is set smaller (dense, then denser); if it still overflows the build stops.
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, pdf] = process.argv.slice(1);
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 } });
  await pg.goto('file://' + src); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(1500);
  const fonts = await pg.evaluate(() => [document.fonts.check('16px "Readex Pro"'), document.fonts.check('16px "Amiri Quran"')]);
  const over = await pg.evaluate(() => { const bad = [];
    document.querySelectorAll('.page').forEach((p, i) => {
      const fits = () => { const last = [...p.children].pop(); return last.getBoundingClientRect().bottom <= p.getBoundingClientRect().bottom - 40; };
      if (!fits()) p.classList.add('dense'); if (!fits()) p.classList.add('denser'); if (!fits()) bad.push(i + 1); });
    document.querySelectorAll('[data-fill]').forEach((f) => { const p = f.closest('.page').getBoundingClientRect(); const r = f.getBoundingClientRect(); f.style.height = Math.max(60, p.bottom - r.top - 48) + 'px'; });
    return { bad, dense: [...document.querySelectorAll('.page.dense')].map((p) => [...document.querySelectorAll('.page')].indexOf(p) + 1) }; });
  const boxes = await pg.evaluate(() => [...document.querySelectorAll('[data-f],[data-c]')].map((e) => { const r = e.getBoundingClientRect(); const P = e.closest('.page'); const pr = P.getBoundingClientRect();
    return { name: e.dataset.f || e.dataset.c, check: !!e.dataset.c, page: [...document.querySelectorAll('.page')].indexOf(P), x: r.left - pr.left, y: r.top - pr.top, w: r.width, h: r.height }; }));
  await pg.pdf({ path: pdf, width: '794px', height: '1123px', printBackground: true, margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  console.log(JSON.stringify({ fonts, over, boxes })); await b.close();
})();"""
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    res = json.loads(subprocess.run(['node', '-e', js, os.path.abspath(src), os.path.abspath(pdf)], capture_output=True, text=True, env=env, check=True).stdout)
    if not all(res['fonts']):
        raise SystemExit('lesson map: a font did not load (Readex Pro, Amiri Quran): %s' % res['fonts'])
    if res['over']['bad']:
        raise SystemExit('lesson map: pages overflow even when set smaller: %s' % res['over']['bad'])
    boxes = res['boxes']
    names = [b['name'] for b in boxes]
    assert len(names) == len(set(names)), 'duplicate field names'
    doc = pymupdf.open(pdf)
    assert doc.page_count == len(html), (doc.page_count, len(html))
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
            w.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE if bx['h'] > 40 else 0
            w.text_fontsize = 11
        page.add_widget(w)
    doc.save(pdf + '.tmp', garbage=3, deflate=True); doc.close(); os.replace(pdf + '.tmp', pdf)
    check_fields(pdf, len(boxes))
    print('lesson map: %d pages (cover, key terms, %d parts), %d lessons (%s without a usable example), %d tick boxes, %d text fields, set smaller: pages %s -> %s'
          % (len(html), len(ORDER), total, '، '.join(n_none), sum(1 for b in boxes if b['check']), sum(1 for b in boxes if not b['check']), res['over']['dense'], pdf))


def check_fields(pdf, n):
    """Fill every field in a copy, save, reopen and read each value back."""
    doc = pymupdf.open(pdf)
    seen = 0
    for page in doc:
        for w in page.widgets():
            if w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
                w.field_value = w.on_state()
            else:
                w.field_value = 'تجربة ' + w.field_name
            w.update()
            seen += 1
    assert seen == n, (seen, n)
    tmp = pdf + '.filltest.pdf'
    doc.save(tmp); doc.close()
    doc = pymupdf.open(tmp)
    for page in doc:
        for w in page.widgets():
            ok = (w.field_value not in (False, 'Off', '', None)) if w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX else (w.field_value == 'تجربة ' + w.field_name)
            assert ok, ('field not filled', w.field_name, w.field_value)
    doc.close(); os.remove(tmp)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(*sys.argv[1:4])
