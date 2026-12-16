# Erzeugt fuer eine Seed-Laenge die Index-Folgen (0-basiert, Index im Seed),
# die in jedem Schritt angehaengt werden.  Aufruf: python3 d08_index_sequences.py <seedlaenge> <schritte>
import sys

seed_len, steps = int(sys.argv[1]), int(sys.argv[2])
idx = list(range(seed_len))          # der "String" als Liste von Seed-Indizes
print(f'Seed-Laenge {seed_len}, {steps} Schritte')
print(f'{"Schritt":>7} {"Pos":>6}  angehaengte Indizes')
print(f'{"Seed":>7} {1:>6}  {"".join(map(str, idx))}')
for step in range(1, steps + 1):
    sub = idx[step - 1:2 * step - 1][::-1]
    print(f'{step:>7} {len(idx) + 1:>6}  {'  '*(steps-step)}{"".join(map(str, sub))}')
    idx += sub
