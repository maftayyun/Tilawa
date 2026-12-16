import re
src=open('/tmp/tw/repo/sample-sakin-2.html').read()
head=src[:src.index('</style>')]
extra=open('extra.css').read(); common=open('common.js').read()
for n,title in ((1,'تلاوة · عيّنة: الحركة (الخرز)'),(2,'تلاوة · عيّنة: الحركة (النبض)')):
    h=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',head)
    html=h+extra+'</style>\n</head>\n<body>\n<div class="app" id="app"></div>\n<script>\n'+open(f'p{n}.js').read()+'\n'+common+'\nrender();\n</script>\n</body>\n</html>\n'
    open(f'/tmp/tw/repo/sample-haraka-{n}.html','w').write(html)
