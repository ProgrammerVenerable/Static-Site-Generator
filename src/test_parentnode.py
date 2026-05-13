import unittest

from htmlnode import ParentNode, LeafNode

class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_parent_with_no_tag(self):
        child_node = LeafNode("span", "child")
        parent = ParentNode(None, [child_node])
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_to_html_with_no_child(self):
        parent = ParentNode("p", None)
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_to_html_with_empty_child(self):
        parent = ParentNode("span", [None])
        with self.assertRaises(ValueError):
            parent.to_html()