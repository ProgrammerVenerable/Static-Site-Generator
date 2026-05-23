from htmlnode import LeafNode
from textnode import TextType, TextNode
from blocktypes import BlockType
from htmlnode import LeafNode, ParentNode
import re
import os
import shutil

def text_node_to_html_node(text_node: TextNode) -> LeafNode:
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

def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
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

def extract_markdown_images(text: str):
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

def text_to_textnodes(text) -> list[TextNode]:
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

def markdown_to_blocks(markdown: str) -> list[str]:
	blocks = list(map(lambda block: block.strip(), markdown.split("\n\n")))
	final_blocks = list(filter(lambda block: block != "", blocks))
	return final_blocks

def block_to_block_type(markdown: str) -> BlockType:
	if markdown.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
		return BlockType.HEADING
	
	if markdown[0:3] == "```" and markdown[-3:] == "```":
		return BlockType.CODE

	lines = markdown.split("\n")
	valid_quotes = True
	valid_u_list = True
	valid_o_list = True

	for line in lines:
		if not line.startswith(">"):
			valid_quotes = False
			break

	for line in lines:
		if not line.startswith("- "):
			valid_u_list = False
			break
	
	for i, line in enumerate(lines, start=1):
		if not line.startswith(f"{i}. "):
			valid_o_list = False
			break
	
	if valid_quotes:
		return BlockType.QUOTE
	
	if valid_u_list:
		return BlockType.UNORDERED_LIST
	
	if valid_o_list:
		return BlockType.ORDERED_LIST
	
	return BlockType.PARAGRAPH

def text_to_children(text: str) -> list[LeafNode]:
	text_nodes = text_to_textnodes(text)
	html_nodes = []
	for node in text_nodes:
		html_nodes.append(text_node_to_html_node(node))

	return html_nodes

def paragraph_to_html_node(block: str) -> ParentNode:
	lines = block.split("\n")
	paragraph = " ". join(lines)
	children = text_to_children(paragraph)
	return ParentNode("p", children)

def heading_to_html_node(block: str) -> ParentNode:
	level = block.count("#")
	if level + 1 >= len(block):
		raise ValueError(f"invalid heading level: {level}")
	
	text = block[level + 1:]
	children = text_to_children(text)
	return ParentNode(f"h{level}", children)

def code_to_html_node(block: str) -> ParentNode:
	text = (block[4:])[:-3]
	text_node = TextNode(text, TextType.CODE)
	children = text_node_to_html_node(text_node)
	return ParentNode("pre", [children])

def quote_to_html_node(block: str) -> ParentNode:
	lines = block.split(">")
	text = list(map(lambda line: line.rstrip("\n").strip(), lines))
	del text[0]
	quotes = " ".join(text)
	children = text_to_children(quotes)
	return ParentNode("blockquote", children)

def ul_to_html_node(block: str) -> ParentNode:
	lines = block.split("\n")
	items = list(map(lambda line: line[2:], lines))
	if items is None:
		raise ValueError("Invalid block")
	children = list(map(lambda line: ParentNode("li", text_to_children(line)), items))
	return ParentNode("ul", children)

def ol_to_html_node(block: str) -> ParentNode:
	lines = block.split("\n")
	items = list(map(lambda line: line[3:], lines))
	if items is None:
		raise ValueError("Invalid block")
	children = list(map(lambda line: ParentNode("li", text_to_children(line)), items))
	return ParentNode("ol", children)


def block_to_html_node(block: str) -> ParentNode:
	block_type = block_to_block_type(block)
	if block_type == BlockType.PARAGRAPH:
		return paragraph_to_html_node(block)

	if block_type == BlockType.HEADING:
		return heading_to_html_node(block)

	if block_type == BlockType.CODE:
		return code_to_html_node(block)

	if block_type == BlockType.QUOTE:
		return quote_to_html_node(block)

	if block_type == BlockType.UNORDERED_LIST:
		return ul_to_html_node(block)

	if block_type == BlockType.ORDERED_LIST:
		return ol_to_html_node(block)

def markdown_to_html_node(markdown: str) -> ParentNode:
	blocks = markdown_to_blocks(markdown)
	children = []
	for block in blocks:
		children.append(block_to_html_node(block))

	return ParentNode("div", children)

import os
import shutil

def copy_all(source, destination):
    source_path = source
    destination_path = destination

    if not os.path.exists(source_path):
        raise ValueError(f"directory {source} not found")

    if os.path.exists(destination_path):
        shutil.rmtree(destination_path)

    os.makedirs(destination_path)

    files_copied = []

    copy_all_r(source_path, destination_path, files_copied)

    return files_copied

def copy_all_r(src_path, destn_path, files_copied):
	for item in os.listdir(src_path):
		src_item = os.path.join(src_path, item)
		destn_item = os.path.join(destn_path, item)
		if os.path.isfile(src_item):
			shutil.copy(src_item, destn_item)
			files_copied.append(destn_item)
		else:
			os.makedirs(destn_item, exist_ok=True)
			copy_all_r(src_item, destn_item, files_copied)

def extract_title(markdown: str):
	lines = markdown.split("\n")

	for line in lines:
		text = line.strip()

		if text.startswith("# "):
			return text.lstrip("# ")
		
	raise ValueError("No h1 header")

def generate_page(base_path, from_path, template_path, dest_path):
	print(f"Generating page {from_path} to {dest_path} using {template_path}")
	
	markdown = ""
	template = ""
	with open(from_path, "r") as f:
		markdown = f.read()

	with open(template_path, "r") as f:
		template = f.read()

	node = markdown_to_html_node(markdown)
	html = node.to_html()

	title = extract_title(markdown)

	template = template.replace("{{ Title }}", title)
	template = template.replace("{{ Content }}", html)
	template = template.replace('href="/', f'href="{base_path}')
	template = template.replace('src="/', f'src="{base_path}')

	parent_dir = os.path.dirname(dest_path)
	os.makedirs(parent_dir, exist_ok=True)
	
	with open(dest_path, "w")as f:
		f.write(template)

def generate_pages_recursive(base_path, dir_path_content, template_path, dest_dir_path):

	for item in os.listdir(dir_path_content):
		item_path = os.path.join(dir_path_content, item)
		dest_path: str = os.path.join(dest_dir_path, item)
		if os.path.isfile(item_path) and item.endswith(".md"):
			dest_path = dest_path.replace(".md", ".html")
			generate_page(base_path, item_path, template_path, dest_path)

		else:
			generate_pages_recursive(base_path, item_path, template_path, dest_path)

