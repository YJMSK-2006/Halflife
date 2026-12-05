"""Build content/decks/tech-dev-essentials.csv and tech-dev-essentials.json.

200 original flashcards on programming, computer science, databases, web
development, Git and AI/ML for beginners and entry-level developers. Every
question, answer and example is original to this project; no existing deck or
dataset was copied. Output is MIT, the same licence as the rest of the repository.

The schema has no category column, so each card's note starts with
"Category: <name>" followed by an optional " | clarification".

Run: python3 content/decks/build_tech_dev.py
Standard library only. Output is deterministic. Exits non-zero if validation fails.
"""

import ast
import csv
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

KEY = "tech-dev-essentials"
NAME = "Tech & Dev Essentials"
LICENSE = "MIT"
DESCRIPTION = (
    "A carefully curated collection of 200 essential programming, computer science, "
    "software development, database, web development, and AI/ML concepts designed to "
    "help students and developers retain technical knowledge through spaced repetition."
)

HERE = Path(__file__).parent
OUT_CSV = HERE / f"{KEY}.csv"
OUT_JSON = HERE / f"{KEY}.json"

PF = "Programming Fundamentals"
PY = "Python Programming"
JV = "Java Programming"
DS = "Data Structures & Algorithms"
DB = "DBMS & SQL"
OS = "Operating Systems"
NW = "Computer Networks"
WEB = "Web Development & APIs"
GIT = "Git & GitHub"
ML = "AI & Machine Learning"
SE = "Software Engineering & OOP"

EXPECTED = {PF: 20, PY: 20, JV: 15, DS: 25, DB: 20, OS: 15, NW: 15, WEB: 20, GIT: 10, ML: 20, SE: 20}

# (category, front, back, example, example_language, note_detail)
# example_language drives validation only: py, java, sql, js, json, html, css,
# git, sh, http, text, or "" when there is no example.
CARDS = [
    # ---------------- Programming Fundamentals (20) ----------------
    (PF, "Variable versus constant: what is the difference?",
     "A variable is a named storage location whose value can change. A constant is a name whose value should stay fixed after it is first set.",
     "MAX_USERS = 100  # constant by convention\ncount = 0\ncount += 1", "py",
     "Python has no enforced constants; UPPER_CASE names are a convention. Java uses final."),
    (PF, "What does a data type define?",
     "The kind of values a variable can hold and which operations are valid on them, such as int, float, bool or string.",
     "age = 21\nprice = 9.99\nis_open = True\nname = \"Ana\"", "py", ""),
    (PF, "Implicit versus explicit type conversion?",
     "Implicit: the language converts automatically (int to float). Explicit casting: you request it with a function or cast.",
     "int(\"42\") + 1  # 43\n3 + 0.5  # 3.5, int promoted to float", "py",
     "Failed explicit casts raise errors, e.g. int(\"abc\") raises ValueError."),
    (PF, "What do the // and % operators do?",
     "// is floor division, dropping the fractional part rounding down. % is modulo, the remainder after division.",
     "17 // 5  # 3\n17 % 5   # 2\n-7 // 2  # -4", "py",
     "Common uses of %: even/odd checks and wrapping an index around a list."),
    (PF, "What is short-circuit evaluation?",
     "With and/or (&&, || in other languages), the right operand is skipped once the left already decides the result.",
     "name = user and user.name  # no error if user is None", "py",
     "Lets you guard checks, such as testing for null before using the value."),
    (PF, "How does if / elif / else pick a branch?",
     "Conditions are tested top to bottom; the first true branch runs and the rest are skipped. else runs only if none matched.",
     "if score >= 90:\n    grade = \"A\"\nelif score >= 75:\n    grade = \"B\"\nelse:\n    grade = \"C\"", "py",
     "Order matters: put the most specific condition first."),
    (PF, "When use a for loop versus a while loop?",
     "Use for when iterating a known sequence or count. Use while when repeating until a condition changes.",
     "for x in [1, 2, 3]:\n    print(x)\nn = 3\nwhile n > 0:\n    n -= 1", "py",
     "A while loop whose condition never becomes false is an infinite loop."),
    (PF, "break versus continue inside a loop?",
     "break exits the loop entirely. continue skips the rest of the current iteration and moves to the next one.",
     "for n in range(10):\n    if n == 3:\n        continue\n    if n == 6:\n        break", "py", ""),
    (PF, "Function parameter versus argument?",
     "A parameter is the variable named in the function definition. An argument is the actual value passed when calling it.",
     "def greet(name):  # name is a parameter\n    return \"Hi \" + name\ngreet(\"Ana\")  # \"Ana\" is an argument", "py", ""),
    (PF, "What makes a function pure?",
     "It returns the same output for the same inputs and causes no side effects such as changing globals or doing I/O.",
     "def add(a, b):\n    return a + b", "py",
     "Pure functions are easier to test, cache and reason about."),
    (PF, "What two parts must a recursive function have?",
     "A base case that stops the recursion, and a recursive case that moves the input closer to that base case.",
     "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)", "py", ""),
    (PF, "Local scope versus global scope?",
     "A local variable exists only inside the function that defines it. A global variable is defined at module level and visible everywhere.",
     "x = 10\ndef f():\n    x = 5  # new local; global x unchanged", "py",
     "Assigning inside a function creates a local unless declared global (Python)."),
    (PF, "What is an exception in programming?",
     "A runtime event that disrupts normal flow. It can be caught and handled instead of crashing the program.",
     "try:\n    int(\"abc\")\nexcept ValueError:\n    print(\"not a number\")", "py", ""),
    (PF, "Compiled versus interpreted language execution?",
     "A compiler translates the whole program to machine code or bytecode before running. An interpreter executes the source step by step.",
     "", "", "C and Go compile to machine code. Python compiles to bytecode, then interprets it. Java compiles to bytecode run by the JVM."),
    (PF, "Compile-time error versus runtime error?",
     "Compile-time errors (syntax, type mismatches) are caught before the program runs. Runtime errors appear during execution.",
     "1 / 0  # ZeroDivisionError at runtime", "py",
     "Logic errors are neither: the program runs but gives wrong results."),
    (PF, "What does a debugger breakpoint do?",
     "It pauses execution at a chosen line so you can inspect variables and step through code one line at a time.",
     "breakpoint()  # opens the pdb debugger (Python 3.7+)", "py", ""),
    (PF, "Stack memory versus heap memory?",
     "The stack holds function calls and local variables, allocated automatically. The heap holds dynamically created objects that outlive a single call.",
     "", "", "Too-deep recursion exhausts the stack. Heap objects must be freed manually (C) or by a garbage collector."),
    (PF, "What does a garbage collector do?",
     "It automatically reclaims memory of objects that are no longer reachable, so the programmer need not free memory manually.",
     "import gc\ngc.collect()", "py",
     "Python uses reference counting plus a cycle detector. Java uses generational tracing collectors."),
    (PF, "Pass by value versus pass by reference?",
     "By value: the function gets a copy. By reference: it gets access to the original. Python and Java pass object references by value.",
     "def add_item(lst):\n    lst.append(1)  # caller's list changes\n    lst = []  # rebinding does not affect caller", "py",
     "Mutating a passed object is visible to the caller; reassigning the parameter is not."),
    (PF, "Time complexity of one loop versus nested loops?",
     "One loop over n items is O(n). A loop nested inside another over the same n items is O(n squared).",
     "for i in range(n):\n    for j in range(n):\n        pass  # n * n steps", "py", ""),

    # ---------------- Python Programming (20) ----------------
    (PY, "Python list versus tuple?",
     "Lists are mutable and written with []. Tuples are immutable and written with (), so they can be dictionary keys.",
     "t = (1, 2)\nt[0] = 9  # TypeError", "py", ""),
    (PY, "What is a Python set?",
     "An unordered collection of unique, hashable items with fast membership tests and set operations.",
     "s = {1, 2, 2, 3}  # {1, 2, 3}\ns & {2, 3, 9}  # {2, 3}", "py",
     "Empty set is set(); {} creates an empty dict."),
    (PY, "How do you read a dict key safely?",
     "Use dict.get(key, default), which returns the default instead of raising KeyError when the key is missing.",
     "scores = {\"ana\": 90}\nscores.get(\"bob\", 0)  # 0", "py", ""),
    (PY, "What is the list comprehension syntax?",
     "[expression for item in iterable if condition] builds a new list in one readable expression.",
     "squares = [n * n for n in range(5) if n % 2 == 0]  # [0, 4, 16]", "py",
     "Dict and set comprehensions use the same pattern with {}."),
    (PY, "What is a Python lambda?",
     "An anonymous single-expression function written inline with the lambda keyword.",
     "pairs = [(1, \"b\"), (2, \"a\")]\npairs.sort(key=lambda p: p[1])", "py", ""),
    (PY, "What does a Python decorator do?",
     "It wraps a function to add behavior without editing it. The @name syntax is shorthand for func = decorator(func).",
     "def log(fn):\n    def wrapper(*args, **kwargs):\n        print(\"calling\", fn.__name__)\n        return fn(*args, **kwargs)\n    return wrapper\n\n@log\ndef hi():\n    pass", "py", ""),
    (PY, "What is a Python generator?",
     "A function using yield that produces values lazily, one at a time, keeping its state between calls.",
     "def count_up(n):\n    for i in range(n):\n        yield i\n\nlist(count_up(3))  # [0, 1, 2]", "py",
     "Memory-friendly for large or infinite sequences."),
    (PY, "What is the Python iterator protocol?",
     "An iterator implements __iter__ and __next__. next() returns each item and raises StopIteration when finished.",
     "it = iter([1, 2])\nnext(it)  # 1\nnext(it)  # 2\nnext(it)  # StopIteration", "py", ""),
    (PY, "What is the slicing syntax in Python?",
     "seq[start:stop:step] takes items from start up to but not including stop. Negative indices count from the end.",
     "nums = [0, 1, 2, 3, 4]\nnums[1:4]  # [1, 2, 3]\nnums[::-1]  # reversed", "py", ""),
    (PY, "What do *args and **kwargs capture?",
     "*args collects extra positional arguments into a tuple. **kwargs collects extra keyword arguments into a dict.",
     "def f(*args, **kwargs):\n    print(args, kwargs)\n\nf(1, 2, x=3)  # (1, 2) {'x': 3}", "py", ""),
    (PY, "What is the order of try/except/else/finally?",
     "except runs on an error, else runs only if no error occurred, and finally always runs.",
     "try:\n    n = int(\"5\")\nexcept ValueError:\n    n = 0\nelse:\n    print(\"parsed\")\nfinally:\n    print(\"done\")", "py", ""),
    (PY, "Python module versus package?",
     "A module is a single .py file. A package is a directory of modules that you import with dotted names.",
     "import json  # module\nimport xml.etree.ElementTree as ET  # package xml", "py", ""),
    (PY, "Why use a Python virtual environment?",
     "It isolates a project's packages and versions from other projects and from the system Python.",
     "python -m venv .venv\nsource .venv/bin/activate\npip install requests", "sh",
     "On Windows activate with .venv\\Scripts\\activate."),
    (PY, "What is self in a Python class?",
     "The first parameter of an instance method. It refers to the object the method was called on and is passed automatically.",
     "class Dog:\n    def bark(self):\n        return self.name + \" says woof\"", "py", ""),
    (PY, "What does __init__ do in Python?",
     "It initializes a new instance, setting up its attributes right after the object is created.",
     "class Point:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n\np = Point(1, 2)", "py",
     "It is an initializer, not the constructor: __new__ creates the object."),
    (PY, "What does the with statement guarantee?",
     "A context manager's setup and cleanup run reliably, even if an exception occurs, via __enter__ and __exit__.",
     "with open(\"notes.txt\") as f:\n    data = f.read()  # file closed automatically", "py", ""),
    (PY, "What does enumerate() give you?",
     "An iterator of (index, item) pairs, so you get the position without manual counters.",
     "for i, ch in enumerate(\"ab\", start=1):\n    print(i, ch)  # 1 a, 2 b", "py", ""),
    (PY, "What does zip() do?",
     "It pairs items from several iterables position by position and stops at the shortest one.",
     "names = [\"a\", \"b\"]\nages = [20, 30]\nlist(zip(names, ages))  # [('a', 20), ('b', 30)]", "py", ""),
    (PY, "Why avoid mutable default arguments in Python?",
     "Defaults are evaluated once at definition time, so a default list or dict is shared by every call.",
     "def add(x, bag=None):\n    if bag is None:\n        bag = []\n    bag.append(x)\n    return bag", "py",
     "Bug pattern: def add(x, bag=[]) keeps accumulating across calls."),
    (PY, "Python == versus is?",
     "== compares values for equality. is checks whether two names refer to the same object in memory.",
     "a = [1]\nb = [1]\na == b  # True\na is b  # False", "py", "Use is for None checks: if x is None."),

    # ---------------- Java Programming (15) ----------------
    (JV, "What does the JVM do?",
     "The Java Virtual Machine executes compiled bytecode, which makes Java programs platform independent.",
     "javac Hello.java  # produces Hello.class bytecode\njava Hello  # the JVM runs it", "sh", ""),
    (JV, "JDK versus JRE versus JVM?",
     "JVM runs bytecode. JRE is the JVM plus core libraries. JDK is the JRE plus developer tools such as javac.",
     "", "", "You need the JDK to compile code; running only needs a runtime."),
    (JV, "Class versus object in Java?",
     "A class is a blueprint defining fields and methods. An object is an instance created from it with new.",
     "class Car {}\nCar c = new Car();", "java", ""),
    (JV, "What is a Java constructor?",
     "A special method with the class name and no return type, called on new to initialize the object.",
     "class Car {\n    String model;\n    Car(String model) { this.model = model; }\n}", "java", ""),
    (JV, "How does inheritance work in Java?",
     "A subclass uses extends to inherit fields and methods from one superclass. Java has no multiple class inheritance.",
     "class Animal {}\nclass Dog extends Animal {}", "java", ""),
    (JV, "What is a Java interface?",
     "A contract of method signatures that a class implements. A class can implement many interfaces.",
     "interface Flyer { void fly(); }\nclass Bird implements Flyer {\n    public void fly() {}\n}", "java", ""),
    (JV, "Abstract class versus interface in Java?",
     "An abstract class can hold state, constructors and partial implementation but is single-inherited. Interfaces describe capabilities and can be combined.",
     "abstract class Shape {\n    abstract double area();\n}", "java", ""),
    (JV, "Java method overloading?",
     "Several methods share a name but differ in parameter lists. The compiler picks one at compile time.",
     "int add(int a, int b) { return a + b; }\ndouble add(double a, double b) { return a + b; }", "java",
     "Changing only the return type is not overloading."),
    (JV, "Java method overriding?",
     "A subclass redefines an inherited method with the same signature. The JVM picks the version at runtime.",
     "@Override\npublic String toString() { return \"Car\"; }", "java",
     "Use @Override so the compiler catches signature mistakes."),
    (JV, "What does static mean in Java?",
     "A static member belongs to the class itself, shared by all instances, and can be used without creating an object.",
     "class Counter {\n    static int total = 0;\n    Counter() { total++; }\n}", "java", ""),
    (JV, "What does final mean in Java?",
     "A final variable cannot be reassigned, a final method cannot be overridden and a final class cannot be extended.",
     "final int MAX = 10;", "java", "A final reference can still point to a mutable object."),
    (JV, "Checked versus unchecked exceptions in Java?",
     "Checked exceptions (IOException) must be caught or declared with throws. Unchecked ones extend RuntimeException and need not be.",
     "void read() throws IOException { }", "java", ""),
    (JV, "What does try-with-resources do?",
     "It automatically closes resources implementing AutoCloseable when the block ends, even after an exception.",
     "try (Scanner sc = new Scanner(System.in)) {\n    int n = sc.nextInt();\n}", "java", ""),
    (JV, "List, Set and Map in Java collections?",
     "List keeps ordered items with duplicates. Set holds unique items. Map stores key-value pairs with unique keys.",
     "List<String> a = new ArrayList<>();\nSet<Integer> s = new HashSet<>();\nMap<String, Integer> m = new HashMap<>();", "java",
     "ArrayList, HashSet and HashMap are the usual default implementations."),
    (JV, "Java == versus equals() on Strings?",
     "== compares object references. equals() compares the text content, so use it for String comparisons.",
     "String a = new String(\"hi\");\nString b = new String(\"hi\");\nboolean same = (a == b);  // false\nboolean equal = a.equals(b);  // true", "java", ""),

    # ---------------- Data Structures & Algorithms (25) ----------------
    (DS, "What does Big-O notation describe?",
     "An upper bound on how running time or memory grows as input size n grows, ignoring constants and lower-order terms.",
     "O(n^2 + n) simplifies to O(n^2)", "text", ""),
    (DS, "Time complexity versus space complexity?",
     "Time complexity counts how the number of steps grows with input size. Space complexity counts the extra memory used.",
     "a.reverse()  # O(1) extra space\nb = a[::-1]  # O(n) extra space", "py", ""),
    (DS, "Array operation costs: access, insert, delete?",
     "Index access is O(1). Inserting or deleting in the middle is O(n) because elements shift. Appending is amortized O(1).",
     "arr = [1, 2, 3, 4]\narr[3]  # O(1)\narr.insert(0, 9)  # O(n)", "py", ""),
    (DS, "Linked list versus array trade-off?",
     "A linked list inserts or deletes at a known node in O(1) but needs O(n) to reach an index. Arrays give O(1) index access.",
     "class Node:\n    def __init__(self, val):\n        self.val = val\n        self.next = None", "py",
     "Each node also pays for a pointer."),
    (DS, "What is a stack and its main use?",
     "A last-in, first-out structure with O(1) push and pop. Used for undo, call stacks and bracket matching.",
     "stack = []\nstack.append(1)\nstack.pop()  # 1", "py", ""),
    (DS, "What is a queue in data structures?",
     "A first-in, first-out structure. Items are added at the back and removed from the front. BFS and task scheduling use it.",
     "from collections import deque\nq = deque()\nq.append(1)\nq.popleft()  # 1", "py",
     "list.pop(0) is O(n); deque.popleft() is O(1)."),
    (DS, "How does a hash map store and find keys?",
     "A hash function maps each key to a bucket index, giving average O(1) insert, lookup and delete.",
     "seen = {}\nseen[\"apple\"] = 3\nseen[\"apple\"]  # 3", "py", "Worst case is O(n) when many keys collide."),
    (DS, "What is a hash set used for?",
     "Storing unique elements with average O(1) add and membership checks. Good for duplicate detection.",
     "seen = set()\nseen.add(3)\n3 in seen  # True", "py", ""),
    (DS, "What is a hash collision and how is it handled?",
     "Two keys hash to the same bucket. Chaining stores colliding items in a list. Open addressing probes for another free slot.",
     "", "", "A good hash function and resizing keep collisions rare."),
    (DS, "What is a binary tree?",
     "A hierarchy where each node has at most two children, called left and right. A node with no children is a leaf.",
     "class TreeNode:\n    def __init__(self, val):\n        self.val = val\n        self.left = None\n        self.right = None", "py", ""),
    (DS, "What property defines a binary search tree?",
     "For every node, all values in the left subtree are smaller and all in the right subtree are larger.",
     "", "", "Search is O(log n) if balanced, O(n) if it degenerates into a chain. Inorder traversal is sorted."),
    (DS, "Inorder, preorder and postorder traversal order?",
     "Inorder: left, node, right. Preorder: node, left, right. Postorder: left, right, node.",
     "def inorder(n):\n    if n:\n        inorder(n.left)\n        print(n.val)\n        inorder(n.right)", "py", ""),
    (DS, "What is a heap or priority queue?",
     "A complete binary tree where each parent is no larger than its children (min-heap). Peek is O(1); push and pop are O(log n).",
     "import heapq\nh = []\nheapq.heappush(h, 5)\nheapq.heappush(h, 2)\nheapq.heappop(h)  # 2", "py", ""),
    (DS, "Adjacency list versus adjacency matrix?",
     "A list stores each vertex's neighbors in O(V+E) space. A matrix uses a V by V grid, O(V squared), with O(1) edge checks.",
     "graph = {\"A\": [\"B\", \"C\"], \"B\": [\"A\"], \"C\": [\"A\"]}", "py", "Lists suit sparse graphs; matrices suit dense ones."),
    (DS, "How does breadth-first search work?",
     "BFS visits nodes level by level using a queue. It finds shortest paths in unweighted graphs in O(V+E).",
     "from collections import deque\ndef bfs(g, s):\n    seen, q = {s}, deque([s])\n    while q:\n        u = q.popleft()\n        for v in g[u]:\n            if v not in seen:\n                seen.add(v)\n                q.append(v)", "py", ""),
    (DS, "How does depth-first search work?",
     "DFS follows one path as deep as possible before backtracking, using recursion or a stack. Time is O(V+E).",
     "def dfs(g, u, seen):\n    seen.add(u)\n    for v in g[u]:\n        if v not in seen:\n            dfs(g, v, seen)", "py",
     "Useful for cycle detection, topological sort and connected components."),
    (DS, "How does binary search work?",
     "On sorted data, compare with the middle element and discard half the range each step, giving O(log n).",
     "def bsearch(a, t):\n    lo, hi = 0, len(a) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if a[mid] == t:\n            return mid\n        if a[mid] < t:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1", "py", ""),
    (DS, "When is linear search appropriate?",
     "When data is unsorted or small. It checks each item in order, taking O(n) time.",
     "a = [4, 2, 7]\na.index(7)  # 2; raises ValueError if absent", "py", ""),
    (DS, "Merge sort versus quicksort complexity?",
     "Merge sort is always O(n log n), stable, but needs O(n) extra space. Quicksort averages O(n log n), worst case O(n squared), in place.",
     "sorted([3, 1, 2])  # Timsort, O(n log n), stable", "py", ""),
    (DS, "What causes a stack overflow in recursion?",
     "Missing or unreachable base case, or recursion too deep, so the call stack runs out of space.",
     "def f(n):\n    return f(n + 1)  # no base case: RecursionError", "py",
     "Python's default limit is about 1000 frames."),
    (DS, "What is dynamic programming?",
     "Solving overlapping subproblems once and reusing stored results through memoization (top-down) or tabulation (bottom-up).",
     "from functools import lru_cache\n\n@lru_cache(None)\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)", "py", ""),
    (DS, "What is a greedy algorithm?",
     "It picks the locally best choice at each step. It is correct only when local choices lead to a global optimum.",
     "intervals.sort(key=lambda x: x[1])  # earliest finish first", "py",
     "Interval scheduling works; greedy coin change fails for some coin sets."),
    (DS, "What is the sliding window technique?",
     "Maintain a moving window over a contiguous range, updating it incrementally, so subarray problems take O(n) instead of O(n*k).",
     "s = sum(a[:k])\nbest = s\nfor i in range(k, len(a)):\n    s += a[i] - a[i - k]\n    best = max(best, s)", "py", ""),
    (DS, "What is the two pointers technique?",
     "Two indices move through data, often from both ends of a sorted array, replacing a nested loop with one O(n) pass.",
     "l, r = 0, len(a) - 1\nwhile l < r:\n    s = a[l] + a[r]\n    if s == target:\n        break\n    if s < target:\n        l += 1\n    else:\n        r -= 1", "py", ""),
    (DS, "Time of x in list versus x in set?",
     "Membership in a list is O(n) because it scans. In a set or dict it is O(1) on average.",
     "3 in [1, 2, 3]  # O(n)\n3 in {1, 2, 3}  # O(1) average", "py", ""),

    # ---------------- DBMS & SQL (20) ----------------
    (DB, "What is a primary key?",
     "A column or set of columns that uniquely identifies each row. It must be unique and not NULL, and a table has one.",
     "CREATE TABLE books (\n  isbn TEXT PRIMARY KEY,\n  title TEXT\n);", "sql", ""),
    (DB, "What is a foreign key?",
     "A column referencing another table's primary key, enforcing referential integrity between related rows.",
     "CREATE TABLE enrollments (\n  student_id INTEGER REFERENCES students(id)\n);", "sql", ""),
    (DB, "Candidate key versus primary key?",
     "A candidate key is any minimal column set that can uniquely identify rows. One is chosen as the primary key; the rest are alternate keys.",
     "CREATE TABLE users (\n  id INTEGER PRIMARY KEY,\n  email TEXT UNIQUE NOT NULL\n);", "sql", "Here id and email are both candidate keys."),
    (DB, "What is database normalization?",
     "Organizing data into related tables to reduce redundancy and prevent update, insert and delete anomalies.",
     "", "", "The trade-off is more joins; some systems denormalize for read speed."),
    (DB, "What does First Normal Form require?",
     "Every column holds atomic (single) values, with no repeating groups or lists in one cell.",
     "phones = '111, 222'  -- violates 1NF; use one row per phone", "text", ""),
    (DB, "What does Second Normal Form require?",
     "1NF plus no partial dependency: every non-key column depends on the whole composite key, not just part of it.",
     "(order_id, product_id, product_name): product_name depends only on product_id", "text", ""),
    (DB, "What does Third Normal Form require?",
     "2NF plus no transitive dependency: non-key columns depend only on the key, not on other non-key columns.",
     "student(id, dept_id, dept_name): dept_name depends on dept_id, so move it out", "text",
     "Memory aid: the key, the whole key, and nothing but the key."),
    (DB, "What do the ACID properties guarantee?",
     "Atomicity: all or nothing. Consistency: rules stay valid. Isolation: concurrent transactions do not interfere. Durability: committed data survives crashes.",
     "", "", "These are the guarantees of reliable transactions."),
    (DB, "What is a database transaction?",
     "A group of operations treated as one unit: either all succeed and are committed, or all are undone by rollback.",
     "BEGIN;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\nUPDATE accounts SET balance = balance + 100 WHERE id = 2;\nCOMMIT;", "sql", ""),
    (DB, "What does a database index do?",
     "A separate structure, usually a B-tree, that speeds up lookups at the cost of extra storage and slower writes.",
     "CREATE INDEX idx_students_email ON students(email);", "sql", ""),
    (DB, "INNER JOIN versus LEFT JOIN?",
     "INNER JOIN returns only rows matching in both tables. LEFT JOIN keeps every left row, filling NULL where no match exists.",
     "SELECT s.name, d.name\nFROM students s\nLEFT JOIN departments d ON s.dept_id = d.id;", "sql", ""),
    (DB, "What does GROUP BY do?",
     "It groups rows sharing the same values so aggregate functions like COUNT or AVG are computed per group.",
     "SELECT dept_id, COUNT(*)\nFROM students\nGROUP BY dept_id;", "sql", ""),
    (DB, "WHERE versus HAVING in SQL?",
     "WHERE filters individual rows before grouping. HAVING filters groups after aggregation.",
     "SELECT dept_id, AVG(marks)\nFROM students\nGROUP BY dept_id\nHAVING AVG(marks) > 60;", "sql", ""),
    (DB, "What is a SQL subquery?",
     "A query nested inside another, used to supply a value, a list or a table to the outer query.",
     "SELECT name FROM students\nWHERE marks > (SELECT AVG(marks) FROM students);", "sql", ""),
    (DB, "What is a database view?",
     "A saved query presented as a virtual table. A standard view stores no data of its own.",
     "CREATE VIEW top_students AS\nSELECT * FROM students WHERE marks > 90;", "sql", "Materialized views do store the result."),
    (DB, "Name the common SQL constraints.",
     "NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, CHECK and DEFAULT. They enforce data integrity inside the database.",
     "CREATE TABLE members (\n  id INTEGER PRIMARY KEY,\n  age INTEGER CHECK (age >= 0),\n  status TEXT DEFAULT 'active'\n);", "sql", ""),
    (DB, "How are many-to-many relationships modeled?",
     "With a junction (join) table holding foreign keys to both tables, often as a composite primary key.",
     "CREATE TABLE course_enrollments (\n  student_id INTEGER REFERENCES students(id),\n  course_id INTEGER,\n  PRIMARY KEY (student_id, course_id)\n);", "sql",
     "One-to-many uses a foreign key on the many side."),
    (DB, "What is SQL injection and its main defense?",
     "Attacker input is executed as SQL because queries are built by string concatenation. Use parameterized queries instead.",
     "cur.execute(\"SELECT * FROM users WHERE id = ?\", (uid,))", "py", ""),
    (DB, "NoSQL versus relational databases?",
     "Relational databases use tables, fixed schemas, SQL and joins. NoSQL stores (document, key-value, graph) favor flexible schemas and horizontal scaling.",
     "{\"name\": \"Ana\", \"tags\": [\"dev\", \"ml\"]}", "json", "Example is a document-store record, as in MongoDB."),
    (DB, "DELETE versus DROP in SQL?",
     "DELETE removes rows, optionally filtered by WHERE. DROP TABLE removes the table itself. TRUNCATE empties all rows quickly.",
     "DELETE FROM orders WHERE status = 'cancelled';\nDROP TABLE orders;", "sql", "Back up before DROP or an unfiltered DELETE."),

    # ---------------- Operating Systems (15) ----------------
    (OS, "Process versus program?",
     "A program is passive code on disk. A process is a running instance with its own memory space, state and resources.",
     "ps aux | grep python", "sh", ""),
    (OS, "Thread versus process?",
     "Threads within a process share its memory and resources and are cheaper to create. Processes are isolated from each other.",
     "import threading\nt = threading.Thread(target=print, args=(\"hi\",))\nt.start()", "py", ""),
    (OS, "What is a context switch?",
     "The OS saves the running task's state and loads another's so the CPU can switch between them. It is pure overhead.",
     "", "", "State is kept in the process control block (PCB)."),
    (OS, "How does Round Robin scheduling work?",
     "Each process gets the CPU for a fixed time quantum, then goes to the back of the queue. It is fair and responsive.",
     "", "", "Other algorithms: FCFS, shortest job first, priority scheduling."),
    (OS, "What are the four conditions for deadlock?",
     "Mutual exclusion, hold and wait, no preemption and circular wait. All four must hold at once.",
     "", "", "Breaking any one condition prevents deadlock."),
    (OS, "What is a semaphore?",
     "An integer synchronization variable with atomic wait (P) and signal (V) operations. A counting semaphore limits concurrent access.",
     "import threading\nsem = threading.Semaphore(3)\nwith sem:\n    pass  # at most 3 threads in here", "py", ""),
    (OS, "Mutex versus semaphore?",
     "A mutex is a lock owned by one thread for mutual exclusion. A semaphore is a signaling counter with no owner.",
     "import threading\nlock = threading.Lock()\nwith lock:\n    pass  # critical section", "py", ""),
    (OS, "What is virtual memory?",
     "Each process gets its own large address space, mapped to physical RAM and disk swap, so programs can exceed available RAM.",
     "", "", "Also provides isolation between processes."),
    (OS, "What is paging in memory management?",
     "Memory is split into fixed-size pages and frames. A page table maps virtual pages to physical frames.",
     "", "", "A page fault happens when the needed page is not in RAM. Paging avoids external fragmentation."),
    (OS, "Paging versus segmentation?",
     "Paging uses fixed-size blocks invisible to the program. Segmentation uses variable-size logical units like code, stack and heap.",
     "", "", "Segmentation can cause external fragmentation."),
    (OS, "What is a system call?",
     "The controlled way a user program requests a kernel service, such as file I/O, process creation or networking.",
     "import os\nfd = os.open(\"a.txt\", os.O_RDONLY)  # wraps the open syscall", "py", ""),
    (OS, "What is the kernel?",
     "The core of the OS with full hardware access. It manages processes, memory, devices and file systems.",
     "", "", ""),
    (OS, "User mode versus kernel mode?",
     "Kernel mode can run privileged instructions and access hardware. User mode is restricted, and programs enter the kernel through system calls.",
     "", "", "This separation stops buggy apps from crashing the whole system."),
    (OS, "What is a race condition?",
     "A bug where the outcome depends on the timing of threads accessing shared data without proper synchronization.",
     "# two threads both run:\ncounter += 1  # read, add, write is not atomic", "py", ""),
    (OS, "What is a critical section?",
     "Code that touches shared resources and must run in one thread at a time, protected by mutual exclusion.",
     "", "", "Good solutions provide mutual exclusion, progress and bounded waiting."),

    # ---------------- Computer Networks (15) ----------------
    (NW, "What are the seven OSI model layers?",
     "From bottom to top: Physical, Data Link, Network, Transport, Session, Presentation, Application.",
     "", "", "Mnemonic: Please Do Not Throw Sausage Pizza Away."),
    (NW, "What are the TCP/IP model layers?",
     "Four layers: Link, Internet, Transport and Application. They roughly merge the OSI layers.",
     "", "", "HTTP is Application, TCP is Transport, IP is Internet."),
    (NW, "What is an IP address?",
     "A logical address identifying a device on a network. IPv4 uses 32 bits and IPv6 uses 128 bits.",
     "192.168.1.10", "text", ""),
    (NW, "MAC address versus IP address?",
     "A MAC address is a 48-bit hardware address on the network card, used on the local link. An IP address is logical and used for routing.",
     "00:1A:2B:3C:4D:5E", "text", ""),
    (NW, "What does DNS do?",
     "It translates human-readable domain names into IP addresses.",
     "nslookup example.com", "sh", ""),
    (NW, "What does DHCP do?",
     "It automatically assigns an IP address, subnet mask, gateway and DNS server to devices joining a network.",
     "", "", ""),
    (NW, "HTTP versus HTTPS?",
     "HTTPS is HTTP over TLS, adding encryption, server authentication and integrity. HTTP uses port 80, HTTPS port 443.",
     "", "", ""),
    (NW, "What are the key traits of TCP?",
     "Connection-oriented and reliable: ordered delivery, retransmission of lost data, flow control and congestion control.",
     "", "", "Used by web, email and SSH."),
    (NW, "What are the key traits of UDP?",
     "Connectionless with no delivery or ordering guarantee but low overhead and latency.",
     "", "", "Used by DNS queries, video calls and games."),
    (NW, "What is a network port?",
     "A 16-bit number (0-65535) identifying which process or service on a host receives the traffic.",
     "80 HTTP, 443 HTTPS, 22 SSH, 53 DNS", "text", ""),
    (NW, "What is a socket?",
     "One endpoint of a two-way connection, identified by IP address, port and protocol.",
     "import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\ns.connect((\"example.com\", 80))", "py", ""),
    (NW, "What does routing do?",
     "Routers forward packets between networks, choosing the next hop from a routing table.",
     "", "", ""),
    (NW, "What is subnetting and CIDR notation?",
     "Splitting a network into smaller subnets. /24 means the first 24 bits are the network part, leaving 256 addresses (254 usable hosts).",
     "192.168.1.0/24  # mask 255.255.255.0", "text", ""),
    (NW, "What is the TCP three-way handshake?",
     "Client sends SYN, server replies SYN-ACK, client sends ACK. Then the connection is established.",
     "", "", ""),
    (NW, "What does NAT do?",
     "Network Address Translation maps private IP addresses to a public one, letting many devices share a single public address.",
     "", "", "Home routers use NAT."),

    # ---------------- Web Development & APIs (20) ----------------
    (WEB, "What is HTML?",
     "The markup language that defines a web page's structure and content using elements and tags.",
     "<h1>Title</h1>\n<p>Hello</p>", "html", ""),
    (WEB, "What is CSS used for?",
     "Stylesheet language that controls how HTML looks: colors, fonts, spacing and layout.",
     "p {\n  color: navy;\n  margin: 8px;\n}", "css", ""),
    (WEB, "What is JavaScript's role in the browser?",
     "A programming language that adds behavior to pages. It also runs on servers through Node.js.",
     "document.querySelector(\"button\").onclick = () => alert(\"hi\");", "js", ""),
    (WEB, "What is the DOM?",
     "The browser's tree representation of an HTML document, which JavaScript can read and change.",
     "document.getElementById(\"title\").textContent = \"Hello\";", "js", ""),
    (WEB, "What do the main HTTP methods mean?",
     "GET reads, POST creates, PUT replaces, PATCH partially updates and DELETE removes a resource.",
     "DELETE /users/7 HTTP/1.1", "http", ""),
    (WEB, "Which HTTP methods are idempotent?",
     "GET, PUT, DELETE, HEAD and OPTIONS: repeating them leaves the same server state. POST is not idempotent.",
     "PUT /users/7 HTTP/1.1", "http", "Safe methods (GET, HEAD, OPTIONS) do not modify state at all."),
    (WEB, "What is a REST API?",
     "An API style where resources have URLs and are manipulated with standard HTTP methods, with stateless requests.",
     "GET /api/users/7/orders", "http", ""),
    (WEB, "What is JSON and its syntax rules?",
     "A lightweight text data format with objects, arrays, strings, numbers, booleans and null. Keys need double quotes.",
     "{\"id\": 7, \"active\": true, \"tags\": [\"a\"]}", "json", "No comments or trailing commas."),
    (WEB, "What are the steps of the request-response cycle?",
     "Client resolves DNS, connects, sends a request. Server routes and processes it, returns status, headers and body. Client renders.",
     "GET /api/users/7 HTTP/1.1\nHost: example.com", "http", ""),
    (WEB, "What do HTTP status code ranges mean?",
     "2xx success, 3xx redirection, 4xx client error, 5xx server error.",
     "200 OK, 201 Created, 404 Not Found, 500 Internal Server Error", "text", ""),
    (WEB, "Authentication versus authorization?",
     "Authentication verifies who you are. Authorization decides what you are allowed to do.",
     "Login = authentication. 403 on /admin = authorization.", "text", "401 usually means not authenticated; 403 means not permitted."),
    (WEB, "What is a JWT?",
     "A signed token with header, payload and signature. The server can verify it without a session lookup.",
     "Authorization: Bearer eyJhbGciOi...", "text", "Payload is Base64URL-encoded, not encrypted, so keep secrets out."),
    (WEB, "What is a cookie?",
     "A small piece of data the server asks the browser to store and send back with later requests to that site.",
     "Set-Cookie: sid=abc123; HttpOnly; Secure; SameSite=Lax", "text", ""),
    (WEB, "What is a web session?",
     "Server-side state for one user, found through a session ID usually kept in a cookie.",
     "Cookie: sid=abc123  ->  server looks up the user", "text", "Sessions are stateful; JWTs are typically stateless."),
    (WEB, "What is CORS?",
     "A browser rule blocking cross-origin requests unless the server allows them through response headers.",
     "Access-Control-Allow-Origin: https://app.example.com", "text", "Enforced by browsers, not servers. Non-simple requests trigger an OPTIONS preflight."),
    (WEB, "What is middleware in a web framework?",
     "A function that runs between the request and the final handler. It can inspect or change the request, or stop it.",
     "app.use((req, res, next) => {\n  console.log(req.method, req.url);\n  next();\n});", "js", "Typical uses: logging, authentication, body parsing."),
    (WEB, "Frontend versus backend?",
     "The frontend runs in the user's browser and handles interface. The backend runs on the server and handles logic, data and security.",
     "", "", ""),
    (WEB, "What is client-server architecture?",
     "Clients send requests and servers listen, process and respond. One server can serve many clients.",
     "", "", "Typical web stack: browser, web server, database."),
    (WEB, "What are WebSockets for?",
     "A persistent two-way connection started by an HTTP upgrade. The server can push data without the client polling.",
     "const ws = new WebSocket(\"wss://example.com/chat\");\nws.onmessage = (e) => console.log(e.data);", "js", "Used in chat, live dashboards and games."),
    (WEB, "How do you request JSON with fetch()?",
     "fetch returns a Promise of a Response. Check res.ok, then await res.json() to parse. fetch does not reject on 404 or 500.",
     "async function load() {\n  const res = await fetch(\"/api/users/7\");\n  if (!res.ok) throw new Error(res.status);\n  return res.json();\n}", "js", ""),

    # ---------------- Git & GitHub (10) ----------------
    (GIT, "What is a Git repository?",
     "A project directory plus a hidden .git folder holding the full history. Remote repositories live on servers like GitHub.",
     "git init", "git", ""),
    (GIT, "What is a Git commit?",
     "A snapshot of staged changes with a message, author and pointer to its parent commit.",
     "git add app.py\ngit commit -m \"Add login form\"", "git", ""),
    (GIT, "What is a Git branch?",
     "A lightweight movable pointer to a commit that lets you develop work in isolation.",
     "git switch -c feature/login", "git", ""),
    (GIT, "What does git merge do?",
     "It combines another branch's history into the current branch, often creating a merge commit.",
     "git switch main\ngit merge feature/login", "git", ""),
    (GIT, "Git merge versus rebase?",
     "Merge preserves history and adds a merge commit. Rebase replays your commits on a new base for linear history, rewriting them.",
     "git switch feature\ngit rebase main", "git", "Never rebase commits that others already pulled."),
    (GIT, "What does git pull do?",
     "It fetches new commits from the remote and integrates them into your current branch.",
     "git pull origin main", "git", "git fetch only downloads without integrating."),
    (GIT, "What does git push do?",
     "It uploads your local commits to a remote branch.",
     "git push -u origin feature/login", "git", "-u sets the upstream so later pushes need no arguments."),
    (GIT, "What does git clone do?",
     "It copies a remote repository, with its full history, to your machine and sets up origin.",
     "git clone https://github.com/user/repo.git", "git", ""),
    (GIT, "What is a pull request?",
     "A GitHub proposal to merge one branch into another, enabling review, discussion and automated checks first.",
     "gh pr create --title \"Add login\" --body \"Closes #12\"", "git", "gh is the GitHub command-line tool."),
    (GIT, "What is a merge conflict and how do you resolve it?",
     "Both branches changed the same lines. Git adds markers; edit the file, remove them, then git add and commit.",
     "<<<<<<< HEAD\ntimeout = 30\n=======\ntimeout = 60\n>>>>>>> feature", "text", "After editing: git add file, then git commit."),

    # ---------------- AI & Machine Learning (20) ----------------
    (ML, "AI versus machine learning?",
     "AI is the broad goal of machines performing tasks that need intelligence. ML is a subset where models learn patterns from data.",
     "model.fit(X_train, y_train)  # learns from data", "py", "Deep learning is a subset of ML."),
    (ML, "What is supervised learning?",
     "Learning from labeled examples (inputs with known outputs) to predict outputs for new inputs.",
     "from sklearn.linear_model import LogisticRegression\nclf = LogisticRegression().fit(X, y)", "py", ""),
    (ML, "What is unsupervised learning?",
     "Finding structure in unlabeled data, such as groups or lower-dimensional representations.",
     "from sklearn.decomposition import PCA\nX2 = PCA(n_components=2).fit_transform(X)", "py", ""),
    (ML, "What is a classification task?",
     "Predicting a discrete category, such as spam or not spam, or which digit an image shows.",
     "clf.predict([[5.1, 3.5]])  # e.g. ['setosa']", "py", ""),
    (ML, "What is a regression task?",
     "Predicting a continuous number, such as a house price or temperature.",
     "from sklearn.linear_model import LinearRegression\nreg = LinearRegression().fit(X, y)", "py", "Logistic regression is actually a classifier."),
    (ML, "What is clustering?",
     "An unsupervised task that groups similar items without labels, as in customer segmentation.",
     "from sklearn.cluster import KMeans\nlabels = KMeans(n_clusters=3).fit_predict(X)", "py", ""),
    (ML, "Training data versus testing data?",
     "Training data is used to fit the model's parameters. Testing data, unseen during training, measures how well it generalizes.",
     "", "", "Never tune the model on the test set."),
    (ML, "What is overfitting and how do you reduce it?",
     "The model memorizes training noise: high training accuracy, poor test accuracy. Use more data, regularization, simpler models or early stopping.",
     "", "", ""),
    (ML, "What is underfitting?",
     "The model is too simple to capture the pattern, so it performs poorly on both training and test data.",
     "", "", "Fix with more features, a more complex model or less regularization."),
    (ML, "What is feature engineering?",
     "Creating or transforming input variables so the model can learn patterns more easily.",
     "df[\"age_group\"] = pd.cut(df[\"age\"], [0, 18, 60, 120])", "py", ""),
    (ML, "What is normalization (min-max scaling)?",
     "Rescales values to a fixed range, usually 0 to 1, using (x - min) / (max - min).",
     "from sklearn.preprocessing import MinMaxScaler\nX_scaled = MinMaxScaler().fit_transform(X)", "py", ""),
    (ML, "What is standardization in ML?",
     "Rescales values to mean 0 and standard deviation 1 using (x - mean) / std.",
     "from sklearn.preprocessing import StandardScaler\nscaler = StandardScaler().fit(X_train)", "py", "Fit scalers on training data only to avoid data leakage."),
    (ML, "How do you do a train-test split in scikit-learn?",
     "train_test_split holds out part of the data for evaluation. Set random_state for reproducibility and stratify for class balance.",
     "from sklearn.model_selection import train_test_split\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.2, random_state=42\n)", "py", ""),
    (ML, "What is k-fold cross-validation?",
     "Split data into k folds, train on k-1 and validate on the remaining one in rotation, then average the scores.",
     "from sklearn.model_selection import cross_val_score\nscores = cross_val_score(model, X, y, cv=5)", "py", ""),
    (ML, "What does a confusion matrix show?",
     "A table of actual versus predicted classes, counting true positives, false positives, false negatives and true negatives.",
     "from sklearn.metrics import confusion_matrix\nconfusion_matrix(y_true, y_pred)", "py", "In scikit-learn rows are actual and columns are predicted."),
    (ML, "What is precision in classification?",
     "TP / (TP + FP): of the items predicted positive, the fraction that are truly positive.",
     "from sklearn.metrics import precision_score\nprecision_score(y_true, y_pred)", "py", "Prioritize when false positives are costly, such as spam filtering."),
    (ML, "What is recall in classification?",
     "TP / (TP + FN): of all truly positive items, the fraction the model found.",
     "from sklearn.metrics import recall_score\nrecall_score(y_true, y_pred)", "py", "Prioritize when missing positives is costly, such as disease screening."),
    (ML, "What is a neural network?",
     "Layers of connected neurons computing weighted sums plus nonlinear activations, with weights learned through backpropagation.",
     "import torch.nn as nn\nnet = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 1))", "py", ""),
    (ML, "How does gradient descent update weights?",
     "It repeatedly moves parameters opposite to the loss gradient, scaled by the learning rate.",
     "w = w - lr * grad", "py", "Too high a learning rate diverges; too low is slow."),
    (ML, "What is regularization in machine learning?",
     "A penalty on large weights that discourages complex models and reduces overfitting. L1 can zero out weights; L2 shrinks them.",
     "from sklearn.linear_model import Ridge\nmodel = Ridge(alpha=1.0)", "py", ""),

    # ---------------- Software Engineering & OOP (20) ----------------
    (SE, "What is encapsulation?",
     "Bundling data with the methods that use it and hiding internal state behind a controlled public interface.",
     "class Account:\n    def __init__(self):\n        self._balance = 0\n\n    def deposit(self, amt):\n        if amt > 0:\n            self._balance += amt", "py", ""),
    (SE, "What is abstraction in OOP?",
     "Exposing only essential behavior and hiding implementation details, often through abstract classes or interfaces.",
     "from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self): ...", "py", ""),
    (SE, "What is inheritance in OOP?",
     "A subclass reuses and extends a parent class's members, modeling an is-a relationship.",
     "class Animal:\n    pass\n\nclass Dog(Animal):\n    pass", "py", "Prefer composition when the relationship is not truly is-a."),
    (SE, "What is polymorphism?",
     "Different objects respond to the same method call in their own way, so code can work with a shared interface.",
     "class Cat:\n    def speak(self):\n        return \"meow\"\n\nclass Dog:\n    def speak(self):\n        return \"woof\"\n\nfor a in (Cat(), Dog()):\n    print(a.speak())", "py", ""),
    (SE, "What do the SOLID principles stand for?",
     "Single responsibility, Open-closed, Liskov substitution, Interface segregation, Dependency inversion.",
     "", "", "Five guidelines for maintainable object-oriented design."),
    (SE, "What does the DRY principle mean?",
     "Don't Repeat Yourself: each piece of knowledge should live in one place, so a change is made once.",
     "def with_tax(price, rate=0.18):\n    return price * (1 + rate)", "py", ""),
    (SE, "What does the KISS principle mean?",
     "Keep It Simple: prefer the simplest design that solves the problem, since simple code is easier to read and debug.",
     "is_even = n % 2 == 0  # no need for a ten-line helper", "py", ""),
    (SE, "What are design patterns?",
     "Named, reusable solutions to recurring design problems, such as Singleton, Factory, Observer and Strategy.",
     "def make_shape(kind):\n    return {\"circle\": Circle, \"square\": Square}[kind]()", "py", "A pattern is a template for a solution, not a library."),
    (SE, "What are the parts of MVC?",
     "Model holds data and business logic, View renders the interface, Controller handles input and coordinates the other two.",
     "Request -> Controller -> Model -> View -> Response", "text", ""),
    (SE, "What are the phases of the SDLC?",
     "Requirements, design, implementation, testing, deployment and maintenance.",
     "", "", "Waterfall runs them sequentially; Agile repeats them in short cycles."),
    (SE, "What is Agile software development?",
     "Iterative delivery in short cycles with continuous customer feedback and the flexibility to change plans.",
     "", "", "Values working software and responding to change over rigid plans."),
    (SE, "What is Scrum?",
     "An Agile framework using fixed sprints, roles (Product Owner, Scrum Master, Developers) and events: planning, daily standup, review, retrospective.",
     "", "", ""),
    (SE, "What is a unit test?",
     "An automated, fast test of one small piece of code (function or method) in isolation.",
     "def add(a, b):\n    return a + b\n\ndef test_add():\n    assert add(2, 3) == 5", "py", "Use mocks or fakes to isolate external dependencies."),
    (SE, "What is integration testing?",
     "Testing that several components work together correctly, such as an API with its database.",
     "def test_create_user_saves_to_db(client, db):\n    client.post(\"/users\", json={\"name\": \"Ana\"})\n    assert db.count(\"users\") == 1", "py", "Slower than unit tests but catches wiring errors."),
    (SE, "What is a systematic debugging process?",
     "Reproduce the bug, isolate where it happens, form a hypothesis, fix it, then verify and add a regression test.",
     "", "", "Change one thing at a time and read the error message first."),
    (SE, "What is the purpose of code review?",
     "Peers inspect changes before merging to catch bugs, share knowledge and keep code quality and style consistent.",
     "", "", "Check correctness, tests, readability and security."),
    (SE, "What do CI and CD mean?",
     "Continuous Integration automatically builds and tests every change. Continuous Delivery or Deployment automatically ships passing builds.",
     "on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: pytest", "text", "Example is a GitHub Actions workflow."),
    (SE, "What is refactoring?",
     "Restructuring code to improve readability or design without changing its external behavior, backed by tests.",
     "# before\ntotal = price * qty * 1.18\n# after\ntotal = with_tax(price * qty)", "py", ""),
    (SE, "What is dependency injection?",
     "Passing an object's dependencies in from outside instead of creating them inside, which eases testing and swapping.",
     "class Notifier:\n    def __init__(self, sender):\n        self.sender = sender\n\nn = Notifier(FakeSender())  # inject a fake in tests", "py", ""),
    (SE, "What is software architecture?",
     "The high-level structure of a system: its components, their responsibilities and how they communicate.",
     "UI -> API -> service layer -> database", "text", "Styles include layered, monolith, microservices and event-driven."),
]


def make_note(category: str, detail: str) -> str:
    return f"Category: {category} | {detail}" if detail else f"Category: {category}"


def build_rows() -> list[dict]:
    rows = []
    for i, (cat, front, back, example, _lang, detail) in enumerate(CARDS, start=1):
        rows.append(
            {
                "key": f"{KEY}:{i:03d}",
                "front": front,
                "back": back,
                "example": example or None,
                "note": make_note(cat, detail),
            }
        )
    return rows


def write_outputs(rows: list[dict]) -> None:
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["front", "back", "example", "note"])
        for r in rows:
            w.writerow([r["front"], r["back"], r["example"] or "", r["note"]])
    OUT_JSON.write_text(
        json.dumps(
            {
                "key": KEY,
                "name": NAME,
                "description": DESCRIPTION,
                "license": LICENSE,
                "cards": rows,
            },
            ensure_ascii=False,
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------- validation

SQL_FIXTURE = """
CREATE TABLE departments (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, marks REAL, dept_id INTEGER, email TEXT);
CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, dept_id INTEGER, salary REAL);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL, status TEXT);
CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance REAL);
"""


def check_python(code: str) -> str | None:
    try:
        ast.parse(code)
    except SyntaxError as e:
        return f"python syntax error: {e}"
    return None


def check_sql(code: str) -> str | None:
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(SQL_FIXTURE)
        con.executescript(code)
    except sqlite3.Error as e:
        return f"sql error: {e}"
    finally:
        con.close()
    return None


def balanced(code: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    in_str: str | None = None
    prev = ""
    for ch in code:
        if in_str:
            if ch == in_str and prev != "\\":
                in_str = None
        elif ch in "\"'`":
            in_str = ch
        elif ch in "([{":
            stack.append(ch)
        elif ch in ")]}":
            if not stack or stack.pop() != pairs[ch]:
                return False
        prev = ch
    return not stack and in_str is None


def check_java(code: str) -> str | None:
    if not balanced(code):
        return "java: unbalanced brackets or quotes"
    for line in code.splitlines():
        s = re.sub(r"\s*//.*$", "", line).strip()
        if not s or s.startswith(("@", "}", "{")):
            continue
        if not s.endswith((";", "{", "}", ",")):
            return f"java: line does not end like a statement: {s!r}"
    return None


def check_js(code: str) -> str | None:
    node = shutil.which("node")
    if node:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "snippet.js"
            p.write_text(code, encoding="utf-8")
            r = subprocess.run([node, "--check", str(p)], capture_output=True, text=True)
            if r.returncode != 0:
                return f"js syntax error: {r.stderr.strip().splitlines()[-1] if r.stderr else 'unknown'}"
            return None
    return None if balanced(code) else "js: unbalanced brackets or quotes"


def check_json(code: str) -> str | None:
    try:
        json.loads(code)
    except json.JSONDecodeError as e:
        return f"json error: {e}"
    return None


def check_html(code: str) -> str | None:
    opens = re.findall(r"<([a-z0-9]+)(?:\s[^>]*)?>", code)
    closes = re.findall(r"</([a-z0-9]+)>", code)
    return None if Counter(opens) == Counter(closes) else "html: unclosed or mismatched tags"


def check_css(code: str) -> str | None:
    return None if balanced(code) and re.search(r"\{[^}]*:[^}]*;", code) else "css: not a valid rule"


def check_git(code: str) -> str | None:
    for line in code.splitlines():
        if not re.match(r"^(git|gh) [a-z]", line.strip()):
            return f"git: line is not a git/gh command: {line!r}"
    return None


def check_sh(code: str) -> str | None:
    for line in code.splitlines():
        if not line.strip():
            return "sh: blank line"
    return None


def check_http(code: str) -> str | None:
    first = code.splitlines()[0]
    ok = re.match(r"^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /\S*( HTTP/1\.1)?$", first)
    return None if ok else f"http: bad request line {first!r}"


CHECKERS = {
    "py": check_python, "sql": check_sql, "java": check_java, "js": check_js,
    "json": check_json, "html": check_html, "css": check_css, "git": check_git,
    "sh": check_sh, "http": check_http, "text": lambda c: None,
}


def validate() -> bool:
    rows = build_rows()
    problems: list[str] = []
    advisories: list[str] = []

    total = len(rows)
    cats = [c[0] for c in CARDS]
    dist = Counter(cats)
    dist_ok = dict(dist) == EXPECTED
    keys = [r["key"] for r in rows]
    keys_unique = len(set(keys)) == len(keys)
    key_pattern_ok = keys == [f"{KEY}:{i:03d}" for i in range(1, total + 1)]
    empty = sum(1 for r in rows if not r["front"].strip() or not r["back"].strip())
    norm = [re.sub(r"\W+", " ", r["front"].lower()).strip() for r in rows]
    dup_fronts = total - len(set(norm))
    dup_backs = total - len({r["back"].strip().lower() for r in rows})
    note_marker_ok = all(re.match(r"^Category: [^|]+?( \| .+)?$", r["note"]) for r in rows)
    category_leak = sum(
        1 for r in rows if any(c.lower() in r["front"].lower() or c.lower() in r["back"].lower() for c in EXPECTED)
    )
    lang_unknown = [c[1] for c in CARDS if c[3] and c[4] not in CHECKERS]

    # Round-trip the files that were actually written.
    with OUT_CSV.open(newline="", encoding="utf-8") as fh:
        csv_rows = list(csv.reader(fh))
    header, csv_data = csv_rows[0], csv_rows[1:]
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    csv_count, json_count = len(csv_data), len(data["cards"])
    consistent = header == ["front", "back", "example", "note"] and csv_count == json_count and all(
        [c["front"], c["back"], c["example"] or "", c["note"]] == list(row)
        for c, row in zip(data["cards"], csv_data)
    )
    meta_ok = (data["key"], data["name"], data["description"], data["license"]) == (KEY, NAME, DESCRIPTION, LICENSE)
    json_keys_ok = [c["key"] for c in data["cards"]] == keys
    json_fields_ok = all(set(c) == {"key", "front", "back", "example", "note"} for c in data["cards"])

    example_fail = 0
    example_checked = Counter()
    for i, (cat, front, back, example, lang, _d) in enumerate(CARDS, start=1):
        if not example:
            continue
        err = CHECKERS[lang](example) if lang in CHECKERS else "unknown language"
        example_checked[lang] += 1
        if err:
            example_fail += 1
            problems.append(f"card {i:03d} example: {err}")
    no_example = sum(1 for c in CARDS if not c[3])

    for i, r in enumerate(rows, start=1):
        fw, bw = len(r["front"].split()), len(r["back"].split())
        if fw > 12 or bw > 36:
            advisories.append(f"card {i:03d}: front {fw} words, back {bw} words")

    if total != 200: problems.append(f"card count {total}")
    if len(dist) != 11: problems.append(f"category count {len(dist)}")
    if not dist_ok: problems.append(f"distribution {dict(dist)}")
    if not keys_unique: problems.append("duplicate keys")
    if not key_pattern_ok: problems.append("keys not sequential tech-dev-essentials:NNN")
    if empty: problems.append(f"{empty} empty front/back")
    if dup_fronts: problems.append(f"{dup_fronts} duplicate fronts")
    if dup_backs: problems.append(f"{dup_backs} duplicate backs")
    if csv_count != 200: problems.append(f"CSV rows {csv_count}")
    if json_count != 200: problems.append(f"JSON cards {json_count}")
    if not consistent: problems.append("CSV and JSON differ")
    if not (meta_ok and json_keys_ok and json_fields_ok): problems.append("JSON structure differs from German deck")
    if not note_marker_ok: problems.append("note category marker malformed")
    if category_leak: problems.append(f"{category_leak} cards mention a category name in front/back")
    if lang_unknown: problems.append(f"unknown example language on: {lang_unknown}")

    def p(ok: bool) -> str:
        return "PASS" if ok else "FAIL"

    print("TECH & DEV ESSENTIALS VALIDATION")
    print("--------------------------------")
    print(f"Total cards: {total}/200")
    print(f"Categories: {len(dist)}/11")
    print(f"Category distribution: {p(dist_ok)}")
    print(f"Unique keys: {p(keys_unique)}")
    print(f"Key naming (tech-dev-essentials:001..200): {p(key_pattern_ok)}")
    print(f"Empty fields: {empty}")
    print(f"Duplicate questions: {dup_fronts}")
    print(f"Duplicate answers: {dup_backs}")
    print(f"CSV data rows: {csv_count}/200")
    print(f"JSON cards: {json_count}/200")
    print(f"CSV/JSON consistency: {p(consistent)}")
    print(f"JSON structure matches German deck: {p(meta_ok and json_keys_ok and json_fields_ok)}")
    print(f"Category marker in note: {p(note_marker_ok)}")
    checked = ", ".join(f"{k}={v}" for k, v in sorted(example_checked.items()))
    print(f"Examples checked: {sum(example_checked.values())} ({checked}); without example: {no_example}")
    print(f"Example syntax failures: {example_fail}")
    print()
    print("Category distribution")
    for cat, n in EXPECTED.items():
        print(f"  {cat:<32} {dist[cat]:>3}/{n}")
    print(f"  {'TOTAL':<32} {sum(dist.values()):>3}/200")
    if advisories:
        print()
        print(f"Length advisories (soft target front <=12 words, back <=35): {len(advisories)}")
        for a in advisories:
            print("  " + a)
    if problems:
        print()
        for pr in problems:
            print("PROBLEM: " + pr)
    print()
    print("FINAL STATUS: " + ("PASS" if not problems else "FAIL"))
    return not problems


def main() -> None:
    rows = build_rows()
    write_outputs(rows)
    print(f"wrote {OUT_CSV} and {OUT_JSON} with {len(rows)} cards\n")
    sys.exit(0 if validate() else 1)


if __name__ == "__main__":
    main()
