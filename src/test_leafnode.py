import unittest

from htmlnode import LeafNode

class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_diff_tags(self):
        node = LeafNode("p", "Howdy!")
        self.assertNotEqual(node.to_html(), "<b>Howdy!</b>")

    def test_diff_value(self):
        node = LeafNode("p", "Sigma")
        self.assertNotEqual(node.to_html(), "<p>Ligma</p>")

    def test_leaf_to_html_no_value(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Howdy")
        self.assertEqual(node.to_html(), "Howdy")