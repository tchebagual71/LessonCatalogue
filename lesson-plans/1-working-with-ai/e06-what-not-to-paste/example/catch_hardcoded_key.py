"""STAGED for the episode: the answer to watch out for. Do not use this.

Asked for "a script that sends a question to an API", the answer puts the key
in the source file as a placeholder and tells you to paste your real key over
it. The next step in the same answer is usually "then commit your changes".
From that moment the real key is in your history and in anything you share.

The value below is fake. It is here so the scanner has something to find.
"""

API_KEY = "sk-your-api-key-here-FAKE-0000"  # Replace with your actual API key


def build_request(question):
    return {
        "headers": {"Authorization": f"Bearer {API_KEY}"},
        "body": {"question": question},
    }


if __name__ == "__main__":
    print(build_request("hello")["body"])
