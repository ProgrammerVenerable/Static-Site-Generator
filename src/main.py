from functions import copy_all, generate_pages_recursive

def main():
    copy_all("static", "public")
    generate_pages_recursive("content", "template.html", "public")

main()