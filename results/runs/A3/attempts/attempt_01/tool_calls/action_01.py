import os, sys
print(os.getcwd())
print(os.listdir('.'))
if os.path.exists('todo.py'):
    print(open('todo.py').read())
if os.path.exists('tasks.json'):
    print('---tasks.json---')
    print(open('tasks.json').read())
