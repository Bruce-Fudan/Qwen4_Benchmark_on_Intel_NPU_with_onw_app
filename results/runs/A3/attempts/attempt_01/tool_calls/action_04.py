import re
src = open('todo.py').read()
start = src.index('def mutate(')
end = src.index('def cmd_add(')
src = src[:start] + src[end:]
src = src.replace('import copy\nimport json\n', 'import copy\nimport json\n')
open('todo.py','w',encoding='utf-8').write(src)
print('mutate' in open('todo.py').read())
import py_compile; py_compile.compile('todo.py', doraise=True); print('ok')
