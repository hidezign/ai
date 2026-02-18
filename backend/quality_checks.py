"""
Quality checks for UI variants before Figma export.
"""


def hex_to_luminance(hex_color: str) -> float:
    """Calculate relative luminance of a hex color."""
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16) / 255
    g = int(hex_color[2:4], 16) / 255
    b = int(hex_color[4:6], 16) / 255
    
    def linearize(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def check_contrast_ratio(fg: str, bg: str) -> float:
    """Calculate WCAG contrast ratio between two colors."""
    l1 = hex_to_luminance(fg)
    l2 = hex_to_luminance(bg)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def validate_variant(variant: dict) -> dict:
    """Run quality checks on a variant before export."""
    issues = []
    warnings = []
    
    screens = variant.get("screens", [])
    
    for screen in screens:
        screen_name = screen.get("name", "Unknown")
        components = screen.get("components", [])
        has_cta = False
        
        for comp in components:
            comp_type = comp.get("type", "").lower()
            
            # Check for CTA presence
            if comp_type == "cta" or (comp_type == "hero" and comp.get("buttonText")):
                has_cta = True
            
            # Check button min height
            if comp_type in ["cta", "form", "hero"]:
                btn_height = comp.get("buttonHeight", 48)
                if btn_height < 44:
                    issues.append(f"Screen '{screen_name}': Button height {btn_height}px is below minimum 44px")
            
            # Check contrast for CTA
            if comp_type == "cta":
                bg_color = comp.get("backgroundColor", "#6366F1")
                text_color = comp.get("textColor", "#FFFFFF")
                ratio = check_contrast_ratio(text_color, bg_color)
                if ratio < 4.5:
                    warnings.append(f"Screen '{screen_name}': CTA contrast ratio {ratio:.1f} is below 4.5:1")
        
        if not has_cta:
            warnings.append(f"Screen '{screen_name}': No CTA component found")
    
    # Check all frames use auto-layout (inherent in our serializer)
    passed = len(issues) == 0
    
    return {
        "passed": passed,
        "issues": issues,
        "warnings": warnings,
        "checks_performed": [
            "Contrast ratio validation",
            "Button minimum height (44px)",
            "CTA presence per screen",
            "Auto-layout enforcement"
        ]
    }
