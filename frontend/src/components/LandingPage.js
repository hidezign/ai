import { useState } from "react";
import { Wand2, Monitor, Tablet, Smartphone, Palette, ChevronDown, Sparkles, Figma, LogOut, Layers, Zap, ArrowRight, Info, ExternalLink, Copy } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { toast } from "sonner";
import axios from "axios";
import { API } from "@/App";
import { motion } from "framer-motion";

const DEVICES = [
  { id: "desktop", label: "Desktop", icon: Monitor, size: "1440×900" },
  { id: "tablet", label: "Tablet", icon: Tablet, size: "768×1024" },
  { id: "mobile", label: "Mobile", icon: Smartphone, size: "375×812" },
];

const PRESETS = [
  { id: "landing_page", label: "Landing Page" },
  { id: "dashboard", label: "Dashboard" },
  { id: "ecommerce", label: "E-Commerce" },
  { id: "portfolio", label: "Portfolio" },
  { id: "blog", label: "Blog" },
  { id: "saas", label: "SaaS App" },
];

export default function LandingPage({ sessionId, figmaConnected, figmaUser, onConnectFigma, onDisconnectFigma, onGenerate }) {
  const [prompt, setPrompt] = useState("");
  const [device, setDevice] = useState("desktop");
  const [preset, setPreset] = useState("landing_page");
  const [primaryColor, setPrimaryColor] = useState("#6366F1");
  const [secondaryColor, setSecondaryColor] = useState("#A855F7");
  const [font, setFont] = useState("Inter");
  const [brandName, setBrandName] = useState("");
  const [loading, setLoading] = useState(false);
  const [showBrand, setShowBrand] = useState(false);
  const [showFigmaSetup, setShowFigmaSetup] = useState(false);
  const [figmaSetupInfo, setFigmaSetupInfo] = useState(null);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }
    setLoading(true);
    try {
      const res = await axios.post(`${API}/generate`, {
        prompt,
        device,
        preset,
        brand: { primaryColor, secondaryColor, font, name: brandName || "Brand" }
      });
      toast.success("UI variants generated!");
      onGenerate(res.data.project_id);
    } catch (err) {
      toast.error("Generation failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleFigmaSetup = async () => {
    try {
      const res = await axios.get(`${API}/figma/setup-info`, {
        params: { origin: window.location.origin }
      });
      setFigmaSetupInfo(res.data);
      setShowFigmaSetup(true);
    } catch {
      toast.error("Failed to get setup info");
    }
  };

  const copyCallbackUrl = () => {
    if (figmaSetupInfo?.callback_url) {
      navigator.clipboard.writeText(figmaSetupInfo.callback_url);
      toast.success("Callback URL copied!");
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] relative overflow-hidden" data-testid="landing-page">
      {/* Background effects */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-indigo-500/5 blur-[120px]" />
        <div className="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-purple-500/5 blur-[120px]" />
      </div>

      {/* Nav */}
      <nav className="relative z-10 flex items-center justify-between px-6 md:px-12 py-5 border-b border-white/5" data-testid="navbar">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center">
            <Layers className="w-4 h-4 text-white" />
          </div>
          <span className="font-heading text-lg font-semibold text-[#EDEDED] tracking-tight">Prompt2UI</span>
        </div>
        <div className="flex items-center gap-4">
          {figmaConnected ? (
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-[#A1A1AA] hover:text-[#EDEDED] gap-2"
                    onClick={onDisconnectFigma}
                    data-testid="figma-disconnect-btn"
                  >
                    <Figma className="w-4 h-4" />
                    <span className="hidden sm:inline">{figmaUser?.name || "Connected"}</span>
                    <LogOut className="w-3 h-3" />
                  </Button>
                </TooltipTrigger>
                <TooltipContent>Disconnect Figma</TooltipContent>
              </Tooltip>
            </TooltipProvider>
          ) : (
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                className="border-white/10 text-[#A1A1AA] hover:text-[#EDEDED] hover:border-white/20 gap-2"
                onClick={onConnectFigma}
                data-testid="figma-connect-btn"
              >
                <Figma className="w-4 h-4" />
                <span className="hidden sm:inline">Connect Figma</span>
              </Button>
              <TooltipProvider>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 text-[#52525B] hover:text-[#A1A1AA]"
                      onClick={handleFigmaSetup}
                      data-testid="figma-setup-btn"
                    >
                      <Info className="w-4 h-4" />
                    </Button>
                  </TooltipTrigger>
                  <TooltipContent>Figma Setup Help</TooltipContent>
                </Tooltip>
              </TooltipProvider>
            </div>
          )}
        </div>
      </nav>

      {/* Hero */}
      <main className="relative z-10 max-w-4xl mx-auto px-6 md:px-12 pt-16 md:pt-24 pb-20">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center mb-12"
        >
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-indigo-500/30 bg-indigo-500/10 mb-6">
            <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
            <span className="text-xs font-medium text-indigo-300 tracking-wide">AI-POWERED UI GENERATION</span>
          </div>
          <h1 className="font-heading text-4xl sm:text-5xl lg:text-6xl font-bold text-[#EDEDED] leading-tight mb-4">
            Describe it. <span className="bg-gradient-to-r from-indigo-500 to-purple-500 bg-clip-text text-transparent">Generate it.</span>
          </h1>
          <p className="text-base md:text-lg text-[#A1A1AA] max-w-xl mx-auto">
            Transform text prompts into multi-screen UI prototypes, then export directly to Figma.
          </p>
        </motion.div>

        {/* Main Input Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.15 }}
          className="glass rounded-2xl p-6 md:p-8 space-y-6"
          data-testid="generation-form"
        >
          {/* Prompt */}
          <div className="space-y-2">
            <Label className="text-[#A1A1AA] text-sm font-medium">Describe your UI</Label>
            <Textarea
              data-testid="prompt-textarea"
              placeholder="A SaaS landing page with a hero section, feature grid, pricing cards, and a contact form..."
              className="min-h-[120px] bg-[#0A0A0A] border-white/10 text-[#EDEDED] placeholder:text-[#52525B] focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20 resize-none text-base"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
          </div>

          {/* Device & Preset Row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A1A1AA] text-sm font-medium">Device</Label>
              <div className="flex gap-2" data-testid="device-selector">
                {DEVICES.map((d) => {
                  const Icon = d.icon;
                  return (
                    <TooltipProvider key={d.id}>
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <button
                            data-testid={`device-${d.id}`}
                            onClick={() => setDevice(d.id)}
                            className={`flex-1 flex items-center justify-center gap-2 px-3 py-2.5 rounded-lg border transition-all duration-200 ${
                              device === d.id
                                ? "border-indigo-500 bg-indigo-500/10 text-indigo-400"
                                : "border-white/10 text-[#52525B] hover:border-white/20 hover:text-[#A1A1AA]"
                            }`}
                          >
                            <Icon className="w-4 h-4" />
                            <span className="text-sm font-medium hidden sm:inline">{d.label}</span>
                          </button>
                        </TooltipTrigger>
                        <TooltipContent>{d.label} ({d.size})</TooltipContent>
                      </Tooltip>
                    </TooltipProvider>
                  );
                })}
              </div>
            </div>

            <div className="space-y-2">
              <Label className="text-[#A1A1AA] text-sm font-medium">Preset</Label>
              <Select value={preset} onValueChange={setPreset} data-testid="preset-selector">
                <SelectTrigger className="bg-[#0A0A0A] border-white/10 text-[#EDEDED]" data-testid="preset-trigger">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-[#121212] border-white/10">
                  {PRESETS.map((p) => (
                    <SelectItem key={p.id} value={p.id} className="text-[#EDEDED] focus:bg-white/10" data-testid={`preset-${p.id}`}>
                      {p.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* Brand Config Toggle */}
          <button
            data-testid="brand-config-toggle"
            onClick={() => setShowBrand(!showBrand)}
            className="flex items-center gap-2 text-sm text-[#A1A1AA] hover:text-[#EDEDED] transition-colors"
          >
            <Palette className="w-4 h-4" />
            <span>Brand Configuration</span>
            <ChevronDown className={`w-4 h-4 transition-transform ${showBrand ? "rotate-180" : ""}`} />
          </button>

          {showBrand && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2"
              data-testid="brand-config"
            >
              <div className="space-y-2">
                <Label className="text-[#A1A1AA] text-sm">Brand Name</Label>
                <Input
                  data-testid="brand-name-input"
                  placeholder="Your Brand"
                  className="bg-[#0A0A0A] border-white/10 text-[#EDEDED] placeholder:text-[#52525B]"
                  value={brandName}
                  onChange={(e) => setBrandName(e.target.value)}
                />
              </div>
              <div className="space-y-2">
                <Label className="text-[#A1A1AA] text-sm">Font</Label>
                <Select value={font} onValueChange={setFont}>
                  <SelectTrigger className="bg-[#0A0A0A] border-white/10 text-[#EDEDED]" data-testid="font-select-trigger">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent className="bg-[#121212] border-white/10">
                    {["Inter", "Poppins", "Roboto", "Montserrat", "DM Sans", "Plus Jakarta Sans"].map((f) => (
                      <SelectItem key={f} value={f} className="text-[#EDEDED] focus:bg-white/10">{f}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label className="text-[#A1A1AA] text-sm">Primary Color</Label>
                <div className="flex gap-2 items-center">
                  <input
                    type="color"
                    value={primaryColor}
                    onChange={(e) => setPrimaryColor(e.target.value)}
                    className="w-10 h-10 rounded-lg cursor-pointer bg-transparent border border-white/10"
                    data-testid="primary-color-input"
                  />
                  <Input
                    value={primaryColor}
                    onChange={(e) => setPrimaryColor(e.target.value)}
                    className="bg-[#0A0A0A] border-white/10 text-[#EDEDED] font-mono text-sm"
                  />
                </div>
              </div>
              <div className="space-y-2">
                <Label className="text-[#A1A1AA] text-sm">Secondary Color</Label>
                <div className="flex gap-2 items-center">
                  <input
                    type="color"
                    value={secondaryColor}
                    onChange={(e) => setSecondaryColor(e.target.value)}
                    className="w-10 h-10 rounded-lg cursor-pointer bg-transparent border border-white/10"
                    data-testid="secondary-color-input"
                  />
                  <Input
                    value={secondaryColor}
                    onChange={(e) => setSecondaryColor(e.target.value)}
                    className="bg-[#0A0A0A] border-white/10 text-[#EDEDED] font-mono text-sm"
                  />
                </div>
              </div>
            </motion.div>
          )}

          {/* Generate Button */}
          <Button
            data-testid="generate-btn"
            onClick={handleGenerate}
            disabled={loading || !prompt.trim()}
            className="w-full h-12 bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white font-semibold text-base rounded-xl shadow-[0_0_20px_rgba(99,102,241,0.3)] hover:shadow-[0_0_30px_rgba(99,102,241,0.5)] transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                Generating 3 variants...
              </span>
            ) : (
              <span className="flex items-center gap-2">
                <Wand2 className="w-5 h-5" />
                Generate UI
              </span>
            )}
          </Button>
        </motion.div>

        {/* Features */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
          className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-16"
        >
          {[
            { icon: Wand2, title: "AI Generation", desc: "3 unique variants from a single prompt" },
            { icon: Layers, title: "Multi-Screen", desc: "Complete prototypes with multiple pages" },
            { icon: Zap, title: "Figma Export", desc: "Export directly to your Figma workspace" },
          ].map((feature, i) => (
            <div
              key={feature.title}
              className="glass rounded-xl p-6 group hover:border-indigo-500/30 transition-all duration-300"
              data-testid={`feature-card-${i}`}
            >
              <div className="w-10 h-10 rounded-lg bg-indigo-500/10 flex items-center justify-center mb-4 group-hover:bg-indigo-500/20 transition-colors">
                <feature.icon className="w-5 h-5 text-indigo-400" />
              </div>
              <h3 className="font-heading font-semibold text-[#EDEDED] mb-1">{feature.title}</h3>
              <p className="text-sm text-[#A1A1AA]">{feature.desc}</p>
            </div>
          ))}
        </motion.div>
      </main>

      {/* Figma Setup Dialog */}
      <Dialog open={showFigmaSetup} onOpenChange={setShowFigmaSetup}>
        <DialogContent className="bg-[#121212] border-white/10 text-[#EDEDED] max-w-lg">
          <DialogHeader>
            <DialogTitle className="font-heading text-lg flex items-center gap-2">
              <Figma className="w-5 h-5" />
              Figma App Setup
            </DialogTitle>
            <DialogDescription className="text-[#A1A1AA]">
              Follow these steps to connect your Figma account
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 mt-2">
            {figmaSetupInfo ? (
              <>
                <div className="space-y-3">
                  <div className="text-sm text-[#A1A1AA]">
                    <p className="font-medium text-[#EDEDED] mb-2">1. Open Figma Developer Settings</p>
                    <a
                      href="https://www.figma.com/developers/apps"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-indigo-400 hover:text-indigo-300 transition-colors"
                      data-testid="figma-dev-link"
                    >
                      figma.com/developers/apps
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                  <div className="text-sm text-[#A1A1AA]">
                    <p className="font-medium text-[#EDEDED] mb-2">2. Add this Callback URL to your app</p>
                    <div className="flex items-center gap-2">
                      <code className="flex-1 bg-[#0A0A0A] text-indigo-300 px-3 py-2 rounded-lg text-xs font-mono break-all border border-white/5" data-testid="callback-url-display">
                        {figmaSetupInfo.callback_url}
                      </code>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-[#A1A1AA] hover:text-[#EDEDED] flex-shrink-0"
                        onClick={copyCallbackUrl}
                        data-testid="copy-callback-url-btn"
                      >
                        <Copy className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>
                  <div className="text-sm text-[#A1A1AA]">
                    <p className="font-medium text-[#EDEDED] mb-1">3. Ensure these scopes are enabled</p>
                    <code className="bg-[#0A0A0A] text-green-400 px-3 py-1.5 rounded-lg text-xs font-mono border border-white/5">file_content:read</code>
                  </div>
                  <div className="text-sm text-[#A1A1AA]">
                    <p className="font-medium text-[#EDEDED] mb-1">4. Save your Figma app, then click below</p>
                  </div>
                </div>
                <Button
                  className="w-full bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white gap-2"
                  onClick={() => { setShowFigmaSetup(false); onConnectFigma(); }}
                  data-testid="connect-after-setup-btn"
                >
                  <Figma className="w-4 h-4" />
                  Connect to Figma
                </Button>
              </>
            ) : (
              <div className="flex items-center justify-center py-8">
                <div className="w-6 h-6 border-2 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" />
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
