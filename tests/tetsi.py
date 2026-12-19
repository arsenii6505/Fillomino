import sys

def read_table(size, cell_width):
    columns, rows = size[0], size[1]
    answer = []
    for i in range(rows):
        row = []
        for j in range(columns):
            sys.stdout.write("|")
            el = sys.stdin.read()
            row.append(el)
            sys.stdout.write(" " * (cell_width - len(el)))
        sys.stdout.write("|\n")
        answer.append(row)
    return answer

a = read_table((3, 2), 2)
print("------------------------")
for i in a:
    print(" ".join(i))




