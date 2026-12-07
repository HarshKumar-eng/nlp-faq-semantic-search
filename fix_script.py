with open('generate_individual_analyses.py', 'rb') as f:
    b = f.read()

b = b.rstrip()
if b.endswith(b'"'):
    b = b[:-1]

with open('generate_individual_analyses.py', 'wb') as f:
    f.write(b + b'\n')

print('Stripped last byte successfully')
