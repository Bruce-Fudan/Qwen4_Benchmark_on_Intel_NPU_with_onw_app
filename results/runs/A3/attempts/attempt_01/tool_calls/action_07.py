import os, io, contextlib, importlib, sys
os.chdir('_test')
if os.path.exists('tasks.json'): os.remove('tasks.json')
sys.path.insert(0, os.path.dirname(os.getcwd()))
import todo

def run(args):
    importlib.reload(todo)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = todo.main(list(args))
    return rc, out.getvalue(), err.getvalue()

def show(*args):
    rc, o, e = run(args)
    print(f"$ {' '.join(args)} -> rc={rc} out={o.strip()!r} err={e.strip()!r}")
    return rc

# undo after add -> reuse id
show('add','a')
show('add','b')
show('undo')
show('add','B')   # should be added 2 (reuse id 2)
print(open('tasks.json').read())
show('list')
# new change clears redo stack
show('redo')      # should be nothing to redo
show('undo')
show('redo')
print('files:', os.listdir('.'))
