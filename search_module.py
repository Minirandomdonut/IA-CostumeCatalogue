from difflib import SequenceMatcher

THRESHOLD = 0.70
MAX_RESULTS = 4

class SearchModule:
    def __init__(self, catalogue):
        self._catalogue = catalogue

    def search(self, query):
        matches = []
        for product in self._catalogue.products():
            score = SequenceMatcher(None, query.lower(), product.name().lower()).ratio()
            if score >= THRESHOLD:
                matches.append((product, score))
        matches.sort(key=lambda match: match[1], reverse=True)
        result = matches[:MAX_RESULTS]
        return result
