from htmlnode import LeafNode
from textnode import TextType, TextNode
import re

def text_node_to_html_node(text_node):
	if not isinstance(text_node.text_type, TextType):
		raise ValueError("invlaid text type")
	
	if text_node.text_type == TextType.TEXT:
		return LeafNode(None, text_node.text)
	
	elif text_node.text_type == TextType.ITALIC:
		return LeafNode("i", text_node.text)

	elif  text_node.text_type == TextType.BOLD:
		return LeafNode("b", text_node.text)
	
	elif text_node.text_type == TextType.CODE:
		return LeafNode("code", text_node.text)
	
	elif text_node.text_type == TextType.LINK:
		return LeafNode("a", text_node.text, {"href": text_node.url})
	
	else:
		return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})

def split_nodes_delimiter(old_nodes, delimiter, text_type):
	new_nodes = []

	for node in old_nodes:
		if node.text_type != TextType.TEXT:
			new_nodes.append(node)
			continue

		parts = node.text.split(delimiter)

		if len(parts) % 2 == 0:
			raise ValueError("Invalid Markdown syntax: unmatched delimiter")

		for i, part in enumerate(parts):
			if part == "":
				continue

			if i % 2 == 0:
				new_nodes.append(TextNode(part, TextType.TEXT))
			else:
				new_nodes.append(TextNode(part, text_type))

	return new_nodes

def extract_markdown_images(text):
	matches = re.findall(r"!\[(.*?)\]\((.*?)\)", text)
	
	return matches

def extract_markdown_links(text):
	matches = re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)", text)

	return matches


def split_nodes_image(old_nodes: list[TextType]) -> list[TextType]:
	new_nodes: list[TextType] = []
	for node in old_nodes:
		if node.text_type != TextType.TEXT:
			new_nodes.append(node)
			continue
		
		text: str = node.text

		pattern = r"(.*?)!\[(.*?)\]\((.*?)\)(.*)"
		matches = re.search(pattern, text)

		if not matches:
			new_nodes.append(node)
			continue


		before = matches.group(1)
		alt = matches.group(2)
		url = matches.group(3)
		after = matches.group(4)

		if before:
			new_nodes.append(TextNode(before, TextType.TEXT))

		new_nodes.append(TextNode(alt, TextType.IMAGE, url))

		if after:
			new_nodes.extend(
                split_nodes_image([TextNode(after, TextType.TEXT)])
            )

	return new_nodes

def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
	new_nodes: list[TextType] = []

	for node in old_nodes:
		if node.text_type != TextType.TEXT:
			new_nodes.append(node)
			continue

		text: str = node.text
		pattern = r"(.*?)(?<!!)\[(.*?)\]\((.*?)\)(.*)"

		matches = re.search(pattern, text)

		if not matches:
			new_nodes.append(node)
			continue

		before = matches.group(1)
		link_text = matches.group(2)
		url = matches.group(3)
		after = matches.group(4)

		if before:
			new_nodes.append(TextNode(before, TextType.TEXT))
			
		new_nodes.append(TextNode(link_text, TextType.LINK, url))

		if after:
			new_nodes.extend(
                split_nodes_link([TextNode(after, TextType.TEXT)])
            )

	return new_nodes

def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]

    types = {
        "**": TextType.BOLD,
        "_": TextType.ITALIC,
        "`": TextType.CODE
    }

    for delimiter, text_type in types.items():
        new_nodes = []
        for node in nodes:
            new_nodes.extend(split_nodes_delimiter([node], delimiter, text_type))
        nodes = new_nodes

    nodes = split_nodes_image(nodes)

    nodes = split_nodes_link(nodes)

    return nodes