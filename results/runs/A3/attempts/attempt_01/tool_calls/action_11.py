import os, shutil
os.chdir('..')
shutil.rmtree('_test', ignore_errors=True)
if os.path.isdir('__pycache__'): shutil.rmtree('__pycache__', ignore_errors=True)
print(sorted(os.listdir('.')))
src = open('todo.py').read()
print(src[src.index('def load_state'):])
