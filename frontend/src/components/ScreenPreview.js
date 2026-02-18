import { useMemo } from "react";

const DEVICE_WIDTHS = {
  desktop: 1200,
  tablet: 768,
  mobile: 375,
};

function NavbarPreview({ component, brand }) {
  const items = component.items || ["Home", "Features", "Pricing", "Contact"];
  return (
    <div className="flex items-center justify-between px-4 py-3 bg-white rounded-t-lg border-b border-gray-100" data-testid="preview-navbar">
      <span className="font-bold text-sm" style={{ color: brand.primaryColor }}>{brand.name || "Brand"}</span>
      <div className="flex gap-4">
        {items.map((item, i) => (
          <span key={i} className="text-xs text-gray-500">{item}</span>
        ))}
      </div>
    </div>
  );
}

function HeroPreview({ component, brand }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-6 bg-gray-50 text-center" data-testid="preview-hero">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">{component.heading || "Welcome"}</h2>
      <p className="text-sm text-gray-500 mb-6 max-w-md">{component.subtext || "Description text"}</p>
      <div
        className="px-6 py-2.5 rounded-lg text-white text-sm font-medium"
        style={{ backgroundColor: brand.primaryColor }}
      >
        {component.buttonText || "Get Started"}
      </div>
    </div>
  );
}

function CardPreview({ component, brand }) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm" data-testid="preview-card">
      <h3 className="font-semibold text-gray-900 text-sm mb-1">{component.title || "Card Title"}</h3>
      <p className="text-xs text-gray-500">{component.body || "Card description"}</p>
    </div>
  );
}

function ListPreview({ component, brand }) {
  const items = component.items || ["Item 1", "Item 2", "Item 3"];
  return (
    <div className="space-y-2 py-4 px-4" data-testid="preview-list">
      {items.map((item, i) => (
        <div key={i} className="flex items-center gap-3">
          <div className="w-2 h-2 rounded-full" style={{ backgroundColor: brand.primaryColor }} />
          <span className="text-sm text-gray-700">{item}</span>
        </div>
      ))}
    </div>
  );
}

function CtaPreview({ component, brand }) {
  return (
    <div
      className="flex flex-col items-center justify-center py-10 px-6 text-center rounded-lg"
      style={{ backgroundColor: brand.primaryColor }}
      data-testid="preview-cta"
    >
      <h3 className="text-lg font-bold text-white mb-4">{component.text || "Ready to start?"}</h3>
      <div className="px-6 py-2.5 rounded-lg bg-white text-sm font-medium" style={{ color: brand.primaryColor }}>
        {component.buttonText || "Sign Up"}
      </div>
    </div>
  );
}

function FormPreview({ component, brand }) {
  const fields = component.fields || ["Email", "Password"];
  return (
    <div className="bg-white rounded-xl border border-gray-100 p-5 space-y-3" data-testid="preview-form">
      {fields.map((field, i) => (
        <div key={i}>
          <label className="text-xs font-medium text-gray-600 mb-1 block">{field}</label>
          <div className="w-full h-9 bg-gray-50 rounded-md border border-gray-200" />
        </div>
      ))}
      <div
        className="w-full py-2.5 rounded-lg text-white text-sm font-medium text-center mt-2"
        style={{ backgroundColor: brand.primaryColor }}
      >
        {component.buttonText || "Submit"}
      </div>
    </div>
  );
}

function FooterPreview({ component }) {
  const links = component.links || ["Privacy", "Terms", "Contact"];
  return (
    <div className="flex items-center justify-center gap-6 py-4 bg-gray-50 rounded-b-lg" data-testid="preview-footer">
      {links.map((link, i) => (
        <span key={i} className="text-xs text-gray-400">{link}</span>
      ))}
    </div>
  );
}

const COMPONENT_MAP = {
  navbar: NavbarPreview,
  hero: HeroPreview,
  card: CardPreview,
  list: ListPreview,
  cta: CtaPreview,
  form: FormPreview,
  footer: FooterPreview,
};

export default function ScreenPreview({ screen, brand, device }) {
  const maxWidth = DEVICE_WIDTHS[device] || 1200;
  const components = screen.components || [];
  
  // Group cards horizontally
  const groupedComponents = useMemo(() => {
    const groups = [];
    let cardGroup = [];
    
    components.forEach((comp) => {
      if (comp.type?.toLowerCase() === "card") {
        cardGroup.push(comp);
      } else {
        if (cardGroup.length > 0) {
          groups.push({ type: "cardGroup", cards: [...cardGroup] });
          cardGroup = [];
        }
        groups.push(comp);
      }
    });
    if (cardGroup.length > 0) {
      groups.push({ type: "cardGroup", cards: cardGroup });
    }
    return groups;
  }, [components]);

  return (
    <div
      className="mx-auto overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm"
      style={{ maxWidth: Math.min(maxWidth, 800) }}
      data-testid="screen-preview-container"
    >
      {groupedComponents.map((item, i) => {
        if (item.type === "cardGroup") {
          return (
            <div key={i} className="grid grid-cols-2 md:grid-cols-3 gap-4 p-4">
              {item.cards.map((card, ci) => (
                <CardPreview key={ci} component={card} brand={brand} />
              ))}
            </div>
          );
        }
        const compType = item.type?.toLowerCase();
        const Renderer = COMPONENT_MAP[compType];
        if (!Renderer) return null;
        return <Renderer key={i} component={item} brand={brand} />;
      })}
    </div>
  );
}
