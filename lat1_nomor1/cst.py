import tree_sitter_python as tsp
from tree_sitter import Language, Parser

parser = Parser(Language(tsp.language()))
src = open("order.py", "rb").read()
tree = parser.parse(src)
print("has_error:", tree.root_node.has_error)

def show(n, d=0):
    if n.is_named:
        txt = ""
        if n.child_count == 0:
            txt = ' "' + src[n.start_byte:n.end_byte].decode() + '"'
        print("  " * d + n.type + txt)
    for c in n.children:
        show(c, d + (1 if n.is_named else 0))

show(tree.root_node)
