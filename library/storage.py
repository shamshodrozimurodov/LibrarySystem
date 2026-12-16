
import json
import os


class Storage:
    def __init__(self, filename="storage.json"):
        self.filename = filename

        if not os.path.exists(self.filename):
            with open(self.filename, "w", encoding="utf-8") as file:
                json.dump({}, file)

    def load(self, collection):
        with open(self.filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get(collection, [])

    def save(self, collection, items):
        with open(self.filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        data[collection] = items

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
