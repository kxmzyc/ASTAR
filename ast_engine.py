import tree_sitter_java as tsjava
from tree_sitter import Language, Parser

JAVA_FILE = "legacy_system.java"
MASK = "<MASKED_SECRET>"
SENSITIVE_EXACT = {"123456", "root"}
SENSITIVE_CONTAINS = ["jdbc:mysql"]


def find_sensitive_strings(node, results):
    if node.type == "string_literal":
        value = node.text.decode("utf-8")
        inner = value.strip('"')
        if inner in SENSITIVE_EXACT or any(s in inner for s in SENSITIVE_CONTAINS):
            results.append((node.start_byte, node.end_byte))
    for child in node.children:
        find_sensitive_strings(child, results)


def mask_source(source_bytes, positions):
    masked = bytearray()
    prev = 0
    for start, end in sorted(positions):
        masked.extend(source_bytes[prev:start])
        masked.extend(f'"{MASK}"'.encode("utf-8"))
        prev = end
    masked.extend(source_bytes[prev:])
    return masked.decode("utf-8")


def main():
    java_lang = Language(tsjava.language())
    parser = Parser(java_lang)

    with open(JAVA_FILE, "rb") as f:
        source = f.read()

    tree = parser.parse(source)
    sensitive_positions = []
    find_sensitive_strings(tree.root_node, sensitive_positions)

    print(f"Found {len(sensitive_positions)} sensitive string(s)\n")
    result = mask_source(source, sensitive_positions)
    print(result)


if __name__ == "__main__":
    main()
