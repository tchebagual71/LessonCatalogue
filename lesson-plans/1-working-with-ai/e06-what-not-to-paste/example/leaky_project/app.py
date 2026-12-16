# SAMPLE FILE FOR THE SCANNER. This one is clean: it reads the key from the
# environment, so there is nothing here for the scanner to find.
import os

api_key = os.environ.get("DEMO_API_KEY", "")
token_count = 0
password_hint = "ask me"
