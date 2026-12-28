import os, io, contextlib, importlib, sys, json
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

st = json.load(open('tasks.json'))
print('after remove+undo:', st)
show('list')
# done no-op should not push history
if os.path.exists('tasks.json'): os.remove('tasks.json')
show('add','t')
show('done','1'); show('done','1')
st = json.load(open('tasks.json'))
print('undo stack len after add+done+noop:', len(st['undo_stack']))
# error cases do not touch state
before = open('tasks.json').read()
show('done','99'); show('done','x'); show('done'); show('done','1','2')
show('remove','99'); show('add')
show('list','extra'); show('undo','extra'); show('redo','extra')
print('state unchanged:', open('tasks.json').read() == before)
print('files:', os.listdir('.'))
# legacy tasks.json without history fields
json.dump({'next_id': 7, 'tasks':[{'id':3,'text':'old','done':False}]}, open('tasks.json','w'))
show('list')
show('add','new')
show('undo')
show('list')
print('files:', os.listdir('.'))
