import os, shutil
print(os.getcwd())
base = '/workspace/.qwen4_bench/runs/A3/attempts/attempt_01/sandbox'
os.chdir(base)
print(sorted(os.listdir('.')))
shutil.rmtree(os.path.join(base,'_test'), ignore_errors=True)
shutil.rmtree(os.path.join(base,'__pycache__'), ignore_errors=True)
print('after cleanup:', sorted(os.listdir('.')))
print(open('todo.py').read())
