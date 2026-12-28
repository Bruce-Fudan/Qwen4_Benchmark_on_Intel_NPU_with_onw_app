import os, io, contextlib, importlib, sys
os.chdir('_test')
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

# redo of a remove restores task with original id and next_id
if os.path.exists('tasks.json'): os.remove('tasks.json')
show('add','x'); show('add','y')
before = open('tasks.json').read()
show('remove','1')
show('undo')
print('restored next_id matches before?', json.load(open('tasks.json'))['next_id'])
import json
print(json.load(open('tasks.json')))
show('list')
# done that changes state pushes history; done no-op does not
if os.path.exists('tasks.json'): os.remove('tasks.json')
show('add','t')
show('done','1'); show('done','1')
st = json.load(open('tasks.json'))
print('undo stack len after add+done+noop:', len(st['undo_stack']))
# error cases don't touch state
show('done','99'); show('done','x'); show('done'); show('done','1','2')
show('remove','99'); show('add')
show('list','extra'); show('undo','extra'); show('redo','extra')
print('files:', os.listdir('.'))
