import datetime


# ---------------------------------------------------------------------------
# Data layer
# ---------------------------------------------------------------------------

class DataStore:
    """Manages an in-memory list of items and persists them to disk."""

    def __init__(self):
        self._items: list[dict] = []

    def add_item(self, value: str) -> None:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        item = {
            "id": len(self._items) + 1,
            "value": value,
            "date": timestamp,
        }
        self._items.append(item)
        print("Item added.")

    def show_items(self) -> None:
        if not self._items:
            print("No items to show.")
            return
        for item in self._items:
            print(f"Item {item['id']} - {item['value']} at {item['date']}")

    def save_to_file(self, filename: str = "data.txt") -> None:
        try:
            with open(filename, "w") as file:
                file.write(str(self._items))
            print(f"Data saved to '{filename}'.")
        except OSError as error:
            print(f"Error saving file: {error}")


# ---------------------------------------------------------------------------
# Auth layer
# ---------------------------------------------------------------------------

class AuthService:
    """Validates user credentials."""

    # NOTE: In production, never store passwords in plain text.
    # Use environment variables or a secrets manager and hash passwords.
    def __init__(self, username: str, password: str):
        self._username = username
        self._password = password

    def authenticate(self, username: str, password: str) -> bool:
        return username == self._username and password == self._password


# ---------------------------------------------------------------------------
# CLI layer
# ---------------------------------------------------------------------------

class CLI:
    """Handles user interaction via the command line."""

    def __init__(self, auth_service: AuthService, data_store: DataStore):
        self._auth = auth_service
        self._store = data_store

    def run(self) -> None:
        username = input("User: ")
        password = input("Pass: ")

        if not self._auth.authenticate(username, password):
            print("Wrong credentials. Access denied.")
            return

        print("Welcome!")
        self._main_loop()

    def _main_loop(self) -> None:
        while True:
            command = input("What to do? (add/show/save/exit): ").strip().lower()

            if command == "exit":
                break
            elif command == "add":
                value = input("Value: ").strip()
                if value:
                    self._store.add_item(value)
                else:
                    print("Value cannot be empty.")
            elif command == "show":
                self._store.show_items()
            elif command == "save":
                self._store.save_to_file()
            else:
                print(f"Unknown command: '{command}'.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    auth_service = AuthService(username="admin", password="12345")
    data_store = DataStore()
    app = CLI(auth_service=auth_service, data_store=data_store)
    app.run()
