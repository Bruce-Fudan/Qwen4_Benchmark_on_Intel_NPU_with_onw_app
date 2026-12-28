import os, io, contextlib, importlib, sys, json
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

def st():
    return json.load(open('tasks.json'))

show('add','one'); show('add','two')
show('done','1')
show('remove','2')
print('before undo tasks:', [(t['id'],t['done']) for t in st()['tasks']], 'next_id', st()['next_id'])
show('undo'); show('undo')
print('after 2 undos:', [(t['id'],t['done']) for t in st()['tasks']], 'next_id', st()['next_id'], 'undo', len(st()['undo_stack']), 'redo', len(st()['redo_stack']))
show('list')
show('redo'); show('redo'); show('redo')
print('after 3 redos:', [(t['id'],t['done']) for t in st()['tasks']], 'next_id', st()['next_id'], 'undo', len(st()['undo_stack']), 'redo', len(st()['redo_stack']))
show('list')
# cross-process-like: fresh state file rewritten, new process reads it
print('files:', os.listdir('.'))
print('json valid:', bool(st()))
