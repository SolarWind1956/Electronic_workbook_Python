# inspection.py

import ast
import inspect
import textwrap
import subprocess
import sys
import tempfile

from pathlib import Path
from typing import get_type_hints
from time import sleep

"""
    Gemini ==============================================================================

    Совершенно не праздный вопрос — на самом деле это очень точное наблюдение о том,
    как в Python устроены «интроспекция» и «рефлексия»
    (и почему модуль называется именно inspect).

    1.  Слово `inspect` в Python шире, чем просто «посмотреть атрибуты»

        В обычной речи мы часто говорим «интроспекция»,
        когда просто заглядываем в
        func.__name__,
        func.__defaults__
        или
        func.__annotations__.

        Модуль `inspect` из стандартной библиотеки Python —
        это целый набор инструментов для `анализа` живых объектов `во время выполнения`:

        -   Сигнатуры и параметры:          inspect.signature(func) разбирает параметры,
                                            позиционность (/), keyword-only (*),
                                            значения по умолчанию и аннотации
                                            в удобные объекты Parameter,
                                            а не в сырые кортежи и словари.

        -   Исходный код и документация:    inspect.getsource(obj),
                                            inspect.getdoc(obj),
                                            inspect.getfile(obj) —
                                            позволяют посмотреть сам текст функции/класса
                                            или понять,
                                            в каком файле они определены.

        -   Стек вызовов и фреймы:      inspect.currentframe(),
                                            inspect.stack() —
                                            дают доступ к контексту выполнения
                                            («кто и откуда вызвал эту функцию»).

        -   Классификация объектов:         inspect.isfunction(),
                                            inspect.ismethod(),
                                            inspect.iscoroutinefunction(),
                                            inspect.isgeneratorfunction() и т.д.

    2.  Зачем `import inspect` нужен, если часть данных есть прямо на объекте?

        Напрямую читать
        func.__annotations__
        или
        func.__defaults__
        можно и без inspect — но «сырые» атрибуты иногда коварны или неудобны:

        func.__defaults__ хранит значения по умолчанию
        только для обычных параметров с дефолтами,
        а func.__kwdefaults__ — отдельно для keyword-only;
        сопоставить их с именами параметров вручную — лишняя морока.

        inspect.signature(func) собирает всё в единую картину.

        Понять, является ли параметр positional-only,
        по одним только спец-атрибутам функции
        без разбора кода сигнатуры сложнее,
        а у inspect.Parameter.kind это представлено явно
        (POSITIONAL_ONLY, POSITIONAL_OR_KEYWORD, KEYWORD_ONLY, VAR_POSITIONAL, VAR_KEYWORD).

    3.  В чём разница с «рефлексией» (и с C++ / type traits)

        В Python `интроспекция`
        (умение программы узнать тип, структуру и свойства объекта в рантайме:
        type(), hasattr(), dir(), getattr(), inspect.*)
        плавно перетекает в `рефлексию`
        (возможность не только прочитать,
        но и динамически вызвать,
        подменить или создать поведение на основе этих сведений —
        например, getattr(obj, name)(), декораторы, фабрики).

        Если проводить параллель с C++,
        там многое решается на этапе компиляции
        (шаблоны, type_traits, constexpr),
        а в Python почти всё происходит динамически в рантайме —
        поэтому `inspect` здесь работает как «рентген» живого объекта в памяти.

        Именно поэтому в lab_utils/inspection.py
        модуль `inspect` ложится так естественно:
        он берёт на себя рутину разбора сигнатур и метаданных,
        чтобы ваша inspect_func_attr()
        выводила понятную картину без лишнего ручного парсинга.
"""
"""
    Gemini ===================================================================

    Квадратные скобки [] в Python — три основные роли:

    1. Литерал списка (создание объекта list):
       items = [1, 2, 3]
       Здесь [] сами по себе конструируют новый список.

    2. Взятие элемента по ключу или индексу (__getitem__):
       student["credits"]      -> обращение к словарю по строковому ключу
       decorated_student[1]    -> обращение к последовательности (кортежу/списку) по индексу
       Здесь [] стоят после выражения/переменной и достают элемент из контейнера.

    3. Параметризация типов в аннотациях:
       dict[str, object]       -> словарь: ключи str, значения object
       tuple[int, dict[str, object]] -> кортеж из int и словаря
       Здесь [] стоят после имени типа в аннотации и задают параметры типа
       (не вызывают dict(...) как функцию!).
"""

"""
    Gemini ===================================================================
"""


def inspect_func_attr(func) -> None:
    print("Интроспекция атрибутов функции", "-" * 45)
    print(f"Имя:                    {func.__name__}")
    print(f"Сигнатура:              {inspect.signature(func)}")
    print(f"Строка документации:    {func.__doc__}")
    print(f"Defaults:               {func.__defaults__}")
    print(f"KW-defaults:            {func.__kwdefaults__}")
    print(f"Аннотации:              {func.__annotations__}")
    print(f"Замыкания:              {func.__closure__}")
    print("-" * 45)


"""
    Gemini ===================================================================
"""


def _infer_body_hints(func, param_names: set[str]) -> dict[str, list[str]]:
    """Лёгкая эвристика по AST тела функции: как используются параметры."""
    hints_by_param: dict[str, set[str]] = {name: set() for name in param_names}
    try:
        src = textwrap.dedent(inspect.getsource(func))
        tree = ast.parse(src)
    except Exception:
        return {k: [] for k in param_names}

    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
            p_name = node.value.id
            if p_name not in hints_by_param:
                continue
            if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                hints_by_param[p_name].add(f"вероятно dict (ключ {node.slice.value!r})")
            elif isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, int):
                hints_by_param[p_name].add(
                    f"вероятно tuple/list/последовательность (индекс [{node.slice.value}])"
                )
            else:
                hints_by_param[p_name].add("индексация [...] (dict / list / tuple)")

        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            p_name = node.value.id
            if p_name in hints_by_param and node.attr in {"keys", "values", "items", "get"}:
                hints_by_param[p_name].add(f"вероятно dict (метод .{node.attr}())")

    return {k: sorted(v) for k, v in hints_by_param.items()}


def inspect_params(func, analyze_body: bool = False) -> None:
    """Показывает параметры, их вид, аннотации и при необходимости — подсказки из тела."""
    print("Интроспекция параметров функции", "-" * 45)
    sig = inspect.signature(func)
    try:
        hints = get_type_hints(func)
    except Exception:
        hints = {}

    body_hints = _infer_body_hints(func, set(sig.parameters)) if analyze_body else {}

    print(f"Параметры {func.__name__}{sig}:")
    if not sig.parameters:
        print("  (параметров нет)")

    for name, param in sig.parameters.items():
        ann = hints.get(name, param.annotation)
        ann_str = "<нет>" if ann is inspect.Parameter.empty else str(ann)
        default_str = (
            "<нет>"
            if param.default is inspect.Parameter.empty
            else repr(param.default)
        )
        line = (
            f"  • {name}: kind={param.kind.name}, "
            f"annotation={ann_str}, default={default_str}"
        )
        if analyze_body and body_hints.get(name):
            line += f" | гипотеза по телу: {', '.join(body_hints[name])}"
        print(line)

    ret = hints.get("return", sig.return_annotation)
    if ret is not inspect.Signature.empty:
        print(f"  -> return: {ret}")
    print("-" * 45)


"""
    Gemini ==================================================================
"""


def check_types(target: str | Path, *, strict: bool = False) -> bool:
    """
        Запускает mypy для файла/пути и выводит читаемую диагностику.

        Возвращает True, если проверка прошла без ошибок, иначе False.
    """
    cmd = [sys.executable, "-m", "mypy"]
    if strict:
        cmd.append("--strict")
    cmd.append(str(target))

    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")

    print(f"Проверка типов (mypy) для: {target}")
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print("[stderr]")
        print(result.stderr.strip())

    ok = result.returncode == 0
    print("Результат: ✅ ОК" if ok else "Результат: ❌ Найдены замечания")
    return ok


def check_code_types(code: str, *, strict: bool = False) -> bool:
    """Проверяет фрагмент кода через `mypy` во временном файле."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", encoding="utf-8", delete=False
    ) as tmp:
        tmp.write(code)
        tmp_path = Path(tmp.name)

    try:
        return check_types(tmp_path, strict=strict)
    finally:
        tmp_path.unlink(missing_ok=True)

# *************************************************************************************


"""
    Gemini ==================================================================
"""


def debug(msg="", print_separator=False):
    frame = inspect.currentframe()
    caller = frame.f_back

    print(f"------- [{frame.f_code.co_name}] {msg} \
    {caller.f_code.co_name}, строка: {caller.f_lineno}")
    if print_separator:
        print("-" * 42)
    #   Обнулим ссылки - Gemini
    del frame, caller


def debug_time(*msg, timestamp=[None]):
    from time import time     # локальный импорт

    frame = inspect.currentframe()
    caller = frame.f_back

    print(f"------- [{frame.f_code.co_name}] {msg} \
    {caller.f_code.co_name}, строка: {caller.f_lineno}")

    if timestamp[0] is None:
        timestamp[0] = time()  # 1
    else:
        now = time()
        print(f" Time elapsed: {now - timestamp[0]:.3f}s")
        timestamp[0] = now    # 2


"""
    Gemini ==================================================================
"""


def as_pretty_function():
    caller = inspect.currentframe().f_back
    func_name = caller.f_code.co_qualname

    # Получаем имена аргументов и локальные переменные кадра
    arg_info = inspect.getargvalues(caller)

    # Собираем обычные параметры: имя=значение
    params = [f"{arg}={arg_info.locals[arg]!r}" for arg in arg_info.args]

    # Если есть *args и **kwargs, добавляем и их
    if arg_info.varargs:
        params.append(f"*{arg_info.varargs}={arg_info.locals[arg_info.varargs]!r}")
    if arg_info.keywords:
        params.append(f"**{arg_info.keywords}={arg_info.locals[arg_info.keywords]!r}")

    print(f"------------ Функция: {func_name}({', '.join(params)})")
# *************************************************************************************


def build_report(
    items: list[str] | None = None,
    filters: dict[str, str] | None = None,
) -> dict[str, object]:
    if items is None:
        items = []
    if filters is None:
        filters = {}
    print(items)
    print(filters)


"""
    ***************************************************************************************************
    def main():
    ***************************************************************************************************
"""


def main():

    print("----- Тестовая часть для проверки разработанного кода")

    inspect_func_attr(build_report)
    inspect_params(build_report)
    # check_code_types(code: str, *, strict: bool = False) -> bool:

    debug(print_separator=True)
    debug("Отладочная информация", True)
    debug()
    debug("Отладочная информация")

    debug_time("Entering buggy piece of code...")
    sleep(0.3)
    debug_time("First step done.")
    sleep(0.5)
    debug_time("Second step done.")


#    ***************************************************************************************************
if __name__ == "__main__":
    main()
