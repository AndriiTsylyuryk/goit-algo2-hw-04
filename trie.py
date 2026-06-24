class TrieNode:
    def __init__(self):
        self.children = {}
        self.value = None


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def put(self, key: str, value=None):
        node = self.root
        for char in key:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.value = value

    def get(self, key: str):
        node = self.root
        for char in key:
            if char not in node.children:
                return None
            node = node.children[char]
        return node.value

    def _collect_words(self, node, prefix, words):
        if node.value is not None:
            words.append(prefix)
        for char, child in node.children.items():
            self._collect_words(child, prefix + char, words)

    def keys_with_prefix(self, prefix: str):
        node = self.root
        for char in prefix:
            if char not in node.children:
                return []
            node = node.children[char]
        words = []
        self._collect_words(node, prefix, words)
        return words

    def keys(self):
        words = []
        self._collect_words(self.root, "", words)
        return words
