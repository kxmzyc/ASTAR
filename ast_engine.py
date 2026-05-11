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


def parse_and_mask(source_code: str) -> dict:
    java_lang = Language(tsjava.language())
    parser = Parser(java_lang)

    source_bytes = source_code.encode("utf-8")
    tree = parser.parse(source_bytes)

    sensitive_positions = []
    find_sensitive_strings(tree.root_node, sensitive_positions)

    details = []
    for start, end in sorted(sensitive_positions):
        original = source_bytes[start:end].decode("utf-8")
        line = source_bytes[:start].count(b"\n") + 1
        details.append({"line": line, "original": original})

    masked_code = mask_source(source_bytes, sensitive_positions)

    return {
        "sensitive_count": len(sensitive_positions),
        "sensitive_details": details,
        "masked_code": masked_code,
    }


def main():
    with open(JAVA_FILE, "rb") as f:
        source = f.read()

    result = parse_and_mask(source.decode("utf-8"))
    print(f"Found {result['sensitive_count']} sensitive string(s)\n")
    print(result["masked_code"])


if __name__ == "__main__":
    main()
