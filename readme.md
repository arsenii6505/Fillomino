# Решатель головоломки 3D Fillomino.

### Примеры использования:
```shell
  python main.py solve puzzle.json
  python main.py solve puzzle.txt -n 1
  python main.py solve puzzle.json -n 5 -o out.json
```
### Параметры:
```text
  -h, --help            вывести подсказку
  -n, --max-solutions N 
                        Сколько решений искать (по умолчанию — ВСЕ)
  -o, --output FILE     Файл для сохранения решений
  --max-print M         Сколько решений печатать в stdout (по умолчанию 5)
```
### Формат puzzle.json
```json
{
    "size": [x_size, y_size, z_size],
    "clues": [
        [x, y, z, value],
        [x, y, z, value],
        ...
    ]
}
```

### Формат puzzle.txt
```text
x_size y_size z_size
x y z value
x y z value
...
```





