from functions import copy_all, generate_pages_recursive
import sys

def main():
    cli = sys.argv
    basepath = ""
    if len(cli) < 2:
        basepath = "/"
    else:
        basepath = cli[1]
    copy_all("static", "docs")
    generate_pages_recursive(basepath, "content", "template.html", "docs")

main()