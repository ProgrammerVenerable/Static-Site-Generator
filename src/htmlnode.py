class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError
    
    def props_to_html(self):
        if self.props is None:
            return ""

        html = ""

        for key, value in self.props.items():
            html += f' {key}="{value}"'

        return html
    
    def __repr__(self):
        return str(f"HTMLNode({self.tag}, {self.value}, {self.children}, {self.props})")
    
    def __eq__(self, other):
        if not isinstance(other, HTMLNode):
            return False
        return (
        self.tag == other.tag and
        self.value == other.value and
        self.children == other.children and
        self.props == other.props
    )


class LeafNode(HTMLNode):

    def __init__(self, tag, value, props=None):
        super().__init__(tag=tag, value=value, props=props)

    def to_html(self):
        if self.value is None:
            raise ValueError("All leaf nodes must have a value")
        
        if self.tag is None:
            return str(self.value)
        
        opening_tag = f"<{self.tag}{self.props_to_html()}>"
        if self.tag == "img":
            return f"{opening_tag}"
        closing_tag = f"</{self.tag}>"

        return f"{opening_tag}{self.value}{closing_tag}"

    def __repr__(self):
        return str(f"LeafNode({self.tag}, {self.value}, {self.props})")
    
class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        super().__init__(tag=tag, children=children, props=props)

    def to_html(self):
        if self.tag is None:
            raise ValueError("All parenet nodes must have a tag")
        
        if self.children is None:
            raise ValueError("All parent nodes must have children")
        
        children_html = ""
        for child in self.children:
            if child is None:
                raise ValueError("child node can't be None")
            children_html += child.to_html()

        return f"<{self.tag}>{children_html}</{self.tag}>"