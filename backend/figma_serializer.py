"""
Figma Node Serializer
Converts UI variant JSON into Figma-compatible node tree structure.
"""
import json
from typing import Any


def hex_to_figma_rgb(hex_color: str) -> dict:
    """Convert hex color to Figma RGB format (0-1 range)."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = ''.join([c * 2 for c in hex_color])
    r = int(hex_color[0:2], 16) / 255
    g = int(hex_color[2:4], 16) / 255
    b = int(hex_color[4:6], 16) / 255
    return {"r": round(r, 4), "g": round(g, 4), "b": round(b, 4), "a": 1}


def create_text_node(name: str, text: str, font_size: int = 16, color: str = "#000000", font_weight: str = "Regular") -> dict:
    return {
        "type": "TEXT",
        "name": name,
        "characters": text,
        "style": {
            "fontFamily": "Inter",
            "fontWeight": font_weight,
            "fontSize": font_size,
            "lineHeight": round(font_size * 1.5),
            "textAlignHorizontal": "LEFT",
            "fills": [{"type": "SOLID", "color": hex_to_figma_rgb(color)}]
        }
    }


def create_rectangle(name: str, width: int, height: int, color: str = "#E5E7EB", corner_radius: int = 8) -> dict:
    return {
        "type": "RECTANGLE",
        "name": name,
        "size": {"width": width, "height": height},
        "cornerRadius": corner_radius,
        "fills": [{"type": "SOLID", "color": hex_to_figma_rgb(color)}]
    }


def create_auto_layout_frame(name: str, direction: str = "VERTICAL", spacing: int = 8, padding: int = 16, children: list = None) -> dict:
    return {
        "type": "FRAME",
        "name": name,
        "layoutMode": direction,
        "primaryAxisSizingMode": "AUTO",
        "counterAxisSizingMode": "FIXED",
        "itemSpacing": spacing,
        "paddingLeft": padding,
        "paddingRight": padding,
        "paddingTop": padding,
        "paddingBottom": padding,
        "children": children or []
    }


def serialize_navbar(component: dict, brand: dict, screen_width: int) -> dict:
    primary_color = brand.get("primaryColor", "#6366F1")
    children = [
        create_text_node("Brand / Logo", brand.get("name", "Brand"), 18, primary_color, "Bold"),
    ]
    nav_items = component.get("items", ["Home", "Features", "Pricing", "Contact"])
    for item in nav_items:
        children.append(create_text_node(f"Nav / {item}", item, 14, "#374151"))
    
    frame = create_auto_layout_frame("Component / Navbar", "HORIZONTAL", 24, 16, children)
    frame["size"] = {"width": screen_width, "height": 64}
    frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#FFFFFF")}]
    return frame


def serialize_hero(component: dict, brand: dict, screen_width: int) -> dict:
    primary_color = brand.get("primaryColor", "#6366F1")
    heading = component.get("heading", "Welcome to our platform")
    subtext = component.get("subtext", "Build something amazing today")
    button_text = component.get("buttonText", "Get Started")
    
    button = create_auto_layout_frame("Component / Button", "HORIZONTAL", 0, 16, [
        create_text_node("Button / Text", button_text, 16, "#FFFFFF", "Medium")
    ])
    button["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb(primary_color)}]
    button["cornerRadius"] = 8
    button["size"] = {"width": 200, "height": 48}
    
    children = [
        create_text_node("Hero / Heading", heading, 48, "#111827", "Bold"),
        create_text_node("Hero / Subtext", subtext, 18, "#6B7280"),
        button
    ]
    
    frame = create_auto_layout_frame("Component / Hero", "VERTICAL", 24, 48, children)
    frame["size"] = {"width": screen_width, "height": 480}
    frame["counterAxisAlignItems"] = "CENTER"
    frame["primaryAxisAlignItems"] = "CENTER"
    return frame


def serialize_card(component: dict, brand: dict, screen_width: int) -> dict:
    title = component.get("title", "Card Title")
    body = component.get("body", "Card description text goes here.")
    
    children = [
        create_text_node("Card / Title", title, 20, "#111827", "SemiBold"),
        create_text_node("Card / Body", body, 14, "#6B7280"),
    ]
    
    frame = create_auto_layout_frame("Component / Card", "VERTICAL", 12, 20, children)
    frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#FFFFFF")}]
    frame["cornerRadius"] = 12
    frame["size"] = {"width": min(360, screen_width - 48), "height": 200}
    frame["effects"] = [{"type": "DROP_SHADOW", "color": {"r": 0, "g": 0, "b": 0, "a": 0.08}, "offset": {"x": 0, "y": 2}, "radius": 8}]
    return frame


def serialize_list(component: dict, brand: dict, screen_width: int) -> dict:
    items = component.get("items", ["Item 1", "Item 2", "Item 3"])
    children = []
    for i, item in enumerate(items):
        row = create_auto_layout_frame(f"List / Item {i+1}", "HORIZONTAL", 12, 12, [
            create_rectangle("List / Bullet", 8, 8, brand.get("primaryColor", "#6366F1"), 4),
            create_text_node(f"List / Text {i+1}", item, 14, "#374151")
        ])
        row["size"] = {"width": screen_width - 48, "height": 40}
        children.append(row)
    
    frame = create_auto_layout_frame("Component / List", "VERTICAL", 4, 16, children)
    frame["size"] = {"width": screen_width - 48, "height": len(items) * 44 + 32}
    return frame


def serialize_cta(component: dict, brand: dict, screen_width: int) -> dict:
    primary_color = brand.get("primaryColor", "#6366F1")
    text = component.get("text", "Ready to get started?")
    button_text = component.get("buttonText", "Sign Up Now")
    
    button = create_auto_layout_frame("CTA / Button", "HORIZONTAL", 0, 16, [
        create_text_node("CTA / Button Text", button_text, 16, primary_color, "Medium")
    ])
    button["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#FFFFFF")}]
    button["cornerRadius"] = 8
    button["size"] = {"width": 200, "height": 48}
    
    children = [
        create_text_node("CTA / Heading", text, 28, "#FFFFFF", "Bold"),
        button
    ]
    
    frame = create_auto_layout_frame("Component / CTA", "VERTICAL", 24, 48, children)
    frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb(primary_color)}]
    frame["size"] = {"width": screen_width, "height": 280}
    frame["counterAxisAlignItems"] = "CENTER"
    frame["primaryAxisAlignItems"] = "CENTER"
    return frame


def serialize_form(component: dict, brand: dict, screen_width: int) -> dict:
    fields = component.get("fields", ["Email", "Password"])
    button_text = component.get("buttonText", "Submit")
    primary_color = brand.get("primaryColor", "#6366F1")
    
    children = []
    for field in fields:
        label = create_text_node(f"Form / Label {field}", field, 14, "#374151", "Medium")
        input_rect = create_rectangle(f"Form / Input {field}", screen_width - 96, 44, "#F3F4F6", 8)
        field_group = create_auto_layout_frame(f"Form / Field {field}", "VERTICAL", 4, 0, [label, input_rect])
        children.append(field_group)
    
    button = create_auto_layout_frame("Form / Button", "HORIZONTAL", 0, 16, [
        create_text_node("Form / Button Text", button_text, 16, "#FFFFFF", "Medium")
    ])
    button["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb(primary_color)}]
    button["cornerRadius"] = 8
    button["size"] = {"width": screen_width - 96, "height": 48}
    children.append(button)
    
    frame = create_auto_layout_frame("Component / Form", "VERTICAL", 16, 24, children)
    frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#FFFFFF")}]
    frame["cornerRadius"] = 12
    frame["size"] = {"width": screen_width - 48, "height": len(fields) * 80 + 120}
    return frame


def serialize_footer(component: dict, brand: dict, screen_width: int) -> dict:
    links = component.get("links", ["Privacy", "Terms", "Contact"])
    children = []
    for link in links:
        children.append(create_text_node(f"Footer / {link}", link, 14, "#9CA3AF"))
    
    frame = create_auto_layout_frame("Component / Footer", "HORIZONTAL", 32, 24, children)
    frame["size"] = {"width": screen_width, "height": 64}
    frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#F9FAFB")}]
    return frame


COMPONENT_SERIALIZERS = {
    "navbar": serialize_navbar,
    "hero": serialize_hero,
    "card": serialize_card,
    "list": serialize_list,
    "cta": serialize_cta,
    "form": serialize_form,
    "footer": serialize_footer,
}

DEVICE_DIMENSIONS = {
    "mobile": {"width": 375, "height": 812},
    "tablet": {"width": 768, "height": 1024},
    "desktop": {"width": 1440, "height": 900},
}


def serialize_variant_to_figma(variant: dict, brand: dict, device: str = "desktop") -> dict:
    """Convert a full variant JSON into a Figma-compatible document structure."""
    dimensions = DEVICE_DIMENSIONS.get(device, DEVICE_DIMENSIONS["desktop"])
    screen_width = dimensions["width"]
    
    screens = variant.get("screens", [])
    figma_pages = []
    
    for screen in screens:
        screen_name = screen.get("name", "Screen")
        components = screen.get("components", [])
        
        screen_children = []
        for comp in components:
            comp_type = comp.get("type", "").lower()
            serializer = COMPONENT_SERIALIZERS.get(comp_type)
            if serializer:
                screen_children.append(serializer(comp, brand, screen_width))
        
        screen_frame = create_auto_layout_frame(f"Frame / {screen_name}", "VERTICAL", 0, 0, screen_children)
        screen_frame["size"] = {"width": screen_width, "height": dimensions["height"]}
        screen_frame["fills"] = [{"type": "SOLID", "color": hex_to_figma_rgb("#FFFFFF")}]
        figma_pages.append(screen_frame)
    
    return {
        "document": {
            "type": "DOCUMENT",
            "name": variant.get("name", "UI Prototype"),
            "children": figma_pages
        },
        "metadata": {
            "device": device,
            "dimensions": dimensions,
            "componentCount": sum(len(s.get("components", [])) for s in screens),
            "screenCount": len(screens)
        }
    }


def generate_svg_from_variant(variant: dict, brand: dict, device: str = "desktop") -> str:
    """Generate an SVG representation of the variant for preview/download."""
    dimensions = DEVICE_DIMENSIONS.get(device, DEVICE_DIMENSIONS["desktop"])
    w = dimensions["width"]
    primary = brand.get("primaryColor", "#6366F1")
    
    svg_parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 2400" width="{w}" height="2400">']
    svg_parts.append(f'<rect width="{w}" height="2400" fill="#FFFFFF"/>')
    
    y_offset = 0
    screens = variant.get("screens", [])
    
    for screen in screens:
        components = screen.get("components", [])
        for comp in components:
            comp_type = comp.get("type", "").lower()
            
            if comp_type == "navbar":
                svg_parts.append(f'<rect x="0" y="{y_offset}" width="{w}" height="64" fill="#FFFFFF" stroke="#E5E7EB"/>')
                svg_parts.append(f'<text x="24" y="{y_offset + 38}" font-family="Inter" font-size="18" font-weight="bold" fill="{primary}">Brand</text>')
                items = comp.get("items", ["Home", "Features", "Pricing"])
                for i, item in enumerate(items):
                    svg_parts.append(f'<text x="{w - 200 + i * 80}" y="{y_offset + 38}" font-family="Inter" font-size="14" fill="#374151">{item}</text>')
                y_offset += 64
                
            elif comp_type == "hero":
                svg_parts.append(f'<rect x="0" y="{y_offset}" width="{w}" height="400" fill="#F9FAFB"/>')
                heading = comp.get("heading", "Welcome")
                subtext = comp.get("subtext", "Description")
                svg_parts.append(f'<text x="{w//2}" y="{y_offset + 140}" font-family="Inter" font-size="42" font-weight="bold" fill="#111827" text-anchor="middle">{heading}</text>')
                svg_parts.append(f'<text x="{w//2}" y="{y_offset + 180}" font-family="Inter" font-size="18" fill="#6B7280" text-anchor="middle">{subtext}</text>')
                btn_text = comp.get("buttonText", "Get Started")
                svg_parts.append(f'<rect x="{w//2 - 80}" y="{y_offset + 220}" width="160" height="48" rx="8" fill="{primary}"/>')
                svg_parts.append(f'<text x="{w//2}" y="{y_offset + 250}" font-family="Inter" font-size="16" fill="#FFFFFF" text-anchor="middle">{btn_text}</text>')
                y_offset += 400
                
            elif comp_type == "card":
                card_w = min(360, w - 48)
                svg_parts.append(f'<rect x="24" y="{y_offset + 16}" width="{card_w}" height="160" rx="12" fill="#FFFFFF" stroke="#E5E7EB"/>')
                svg_parts.append(f'<text x="44" y="{y_offset + 56}" font-family="Inter" font-size="18" font-weight="600" fill="#111827">{comp.get("title", "Card")}</text>')
                svg_parts.append(f'<text x="44" y="{y_offset + 84}" font-family="Inter" font-size="14" fill="#6B7280">{comp.get("body", "Description")}</text>')
                y_offset += 192
                
            elif comp_type == "cta":
                svg_parts.append(f'<rect x="0" y="{y_offset}" width="{w}" height="240" fill="{primary}"/>')
                svg_parts.append(f'<text x="{w//2}" y="{y_offset + 100}" font-family="Inter" font-size="28" font-weight="bold" fill="#FFFFFF" text-anchor="middle">{comp.get("text", "CTA")}</text>')
                svg_parts.append(f'<rect x="{w//2 - 80}" y="{y_offset + 130}" width="160" height="48" rx="8" fill="#FFFFFF"/>')
                svg_parts.append(f'<text x="{w//2}" y="{y_offset + 160}" font-family="Inter" font-size="16" fill="{primary}" text-anchor="middle">{comp.get("buttonText", "Action")}</text>')
                y_offset += 240
                
            elif comp_type == "form":
                fields = comp.get("fields", ["Email", "Password"])
                form_h = len(fields) * 72 + 100
                svg_parts.append(f'<rect x="24" y="{y_offset + 16}" width="{w - 48}" height="{form_h}" rx="12" fill="#FFFFFF" stroke="#E5E7EB"/>')
                for i, field in enumerate(fields):
                    fy = y_offset + 48 + i * 72
                    svg_parts.append(f'<text x="44" y="{fy}" font-family="Inter" font-size="14" fill="#374151">{field}</text>')
                    svg_parts.append(f'<rect x="44" y="{fy + 8}" width="{w - 136}" height="44" rx="8" fill="#F3F4F6"/>')
                btn_y = y_offset + 48 + len(fields) * 72
                svg_parts.append(f'<rect x="44" y="{btn_y}" width="{w - 136}" height="48" rx="8" fill="{primary}"/>')
                svg_parts.append(f'<text x="{w//2}" y="{btn_y + 30}" font-family="Inter" font-size="16" fill="#FFFFFF" text-anchor="middle">{comp.get("buttonText", "Submit")}</text>')
                y_offset += form_h + 32
                
            elif comp_type == "footer":
                svg_parts.append(f'<rect x="0" y="{y_offset}" width="{w}" height="64" fill="#F9FAFB"/>')
                links = comp.get("links", ["Privacy", "Terms", "Contact"])
                for i, link in enumerate(links):
                    svg_parts.append(f'<text x="{24 + i * 100}" y="{y_offset + 38}" font-family="Inter" font-size="14" fill="#9CA3AF">{link}</text>')
                y_offset += 64
                
            elif comp_type == "list":
                items = comp.get("items", ["Item 1", "Item 2"])
                for i, item in enumerate(items):
                    iy = y_offset + 16 + i * 36
                    svg_parts.append(f'<circle cx="36" cy="{iy + 10}" r="4" fill="{primary}"/>')
                    svg_parts.append(f'<text x="52" y="{iy + 16}" font-family="Inter" font-size="14" fill="#374151">{item}</text>')
                y_offset += len(items) * 36 + 32
    
    svg_parts.append('</svg>')
    return '\n'.join(svg_parts)
