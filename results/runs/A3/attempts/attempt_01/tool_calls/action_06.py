import os, io, json, contextlib, importlib, sys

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

show('list')
show('add','buy','milk')
show('add','walk','dog')
show('list')
show('done','1')
show('done','1')
show('list')
show('remove','2')
show('list')
show('undo')
show('list')
print('state:', open('tasks.json').read())
show('undo')
show('list')
show('undo')
show('undo')
show('redo')
show('redo')
show('redo')
print('files:', os.listdir('.'))
