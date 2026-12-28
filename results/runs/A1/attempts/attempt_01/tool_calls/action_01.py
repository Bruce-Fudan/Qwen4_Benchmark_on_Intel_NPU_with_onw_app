import os
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__')]
    for f in files:
        print(os.path.join(root, f))
print('---')
for p in ['interval_tools/intervals.py', 'tests/test_intervals.py']:
    if os.path.exists(p):
        print('='*20, p)
        print(open(p).read())
