import os

def parse_env():
    with open(os.path.abspath(".env"), 'r') as env:
        lines = env.readlines
        for _ in lines():
            if _.startswith("#"):
                continue
            if _ == "\n":
                continue

            content = _.split("=", 1)
            os.environ[content[0].strip()] = content[1].strip().strip("'").strip('"')