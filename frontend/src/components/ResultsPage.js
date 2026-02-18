import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft, Figma, Download, Copy, Check, AlertTriangle, CheckCircle, Layers, ExternalLink, Code2, Eye } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { toast } from "sonner";
import axios from "axios";
import { API } from "@/App";
import { motion } from "framer-motion";
import ScreenPreview from "@/components/ScreenPreview";

export default function ResultsPage({ sessionId, figmaConnected, figmaUser, onConnectFigma }) {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(null);
  const [exportResults, setExportResults] = useState({});
  const [activeVariant, setActiveVariant] = useState(0);
  const [viewMode, setViewMode] = useState("preview");

  useEffect(() => {
    fetchProject();
  }, [projectId]);

  const fetchProject = async () => {
    try {
      const res = await axios.get(`${API}/projects/${projectId}`);
      setProject(res.data);
    } catch {
      toast.error("Failed to load project");
      navigate("/");
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (variantIndex) => {
    if (!figmaConnected) {
      onConnectFigma();
      return;
    }
    setExporting(variantIndex);
    try {
      const res = await axios.post(`${API}/export-to-figma`, {
        project_id: projectId,
        variant_index: variantIndex,
        session_id: sessionId,
      });
      setExportResults((prev) => ({ ...prev, [variantIndex]: res.data }));
      toast.success("Export data generated! Download the files below.");
    } catch {
      toast.error("Export failed");
    } finally {
      setExporting(null);
    }
  };

  const downloadFile = (content, filename, type) => {
    const blob = new Blob([typeof content === "string" ? content : JSON.stringify(content, null, 2)], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const copyToClipboard = async (content) => {
    const text = typeof content === "string" ? content : JSON.stringify(content, null, 2);
    await navigator.clipboard.writeText(text);
    toast.success("Copied to clipboard!");
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center" data-testid="loading-state">
        <div className="text-center">
          <div className="w-12 h-12 border-2 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin mx-auto mb-4" />
          <p className="text-[#A1A1AA]">Loading project...</p>
        </div>
      </div>
    );
  }

  if (!project) return null;

  const variants = project.variants || [];
  const qualityResults = project.quality_results || [];
  const currentVariant = variants[activeVariant];

  return (
    <div className="min-h-screen bg-[#050505]" data-testid="results-page">
      {/* Top Bar */}
      <nav className="flex items-center justify-between px-6 md:px-12 py-4 border-b border-white/5 sticky top-0 z-50 bg-[#050505]/90 backdrop-blur-md">
        <div className="flex items-center gap-4">
          <Button
            variant="ghost"
            size="sm"
            className="text-[#A1A1AA] hover:text-[#EDEDED] gap-2"
            onClick={() => navigate("/")}
            data-testid="back-btn"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </Button>
          <div className="h-4 w-px bg-white/10" />
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            <span className="font-heading font-medium text-[#EDEDED] text-sm">Prompt2UI</span>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {figmaConnected && (
            <Badge variant="outline" className="border-green-500/30 text-green-400 bg-green-500/10 gap-1.5" data-testid="figma-badge">
              <Figma className="w-3 h-3" />
              {figmaUser?.name || "Connected"}
            </Badge>
          )}
        </div>
      </nav>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-8">
        {/* Project Info */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <p className="text-xs text-[#52525B] uppercase tracking-wider mb-1">Prompt</p>
          <p className="text-[#EDEDED] text-lg font-medium leading-relaxed" data-testid="project-prompt">
            {project.prompt}
          </p>
          <div className="flex gap-3 mt-3">
            <Badge variant="secondary" className="bg-white/5 text-[#A1A1AA]" data-testid="device-badge">
              {project.device}
            </Badge>
            <Badge variant="secondary" className="bg-white/5 text-[#A1A1AA]" data-testid="preset-badge">
              {project.preset}
            </Badge>
          </div>
        </motion.div>

        {/* Variant Tabs */}
        <div className="flex items-center gap-4 mb-6 overflow-x-auto pb-2">
          {variants.map((variant, i) => (
            <button
              key={i}
              data-testid={`variant-tab-${i}`}
              onClick={() => setActiveVariant(i)}
              className={`flex-shrink-0 px-4 py-2.5 rounded-lg border transition-all duration-200 ${
                activeVariant === i
                  ? "border-indigo-500 bg-indigo-500/10 text-indigo-400"
                  : "border-white/10 text-[#A1A1AA] hover:border-white/20 hover:text-[#EDEDED]"
              }`}
            >
              <span className="text-sm font-medium">{variant.name || `Variant ${i + 1}`}</span>
            </button>
          ))}
        </div>

        {/* Active Variant */}
        {currentVariant && (
          <motion.div
            key={activeVariant}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            {/* Variant Header */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="font-heading text-xl font-semibold text-[#EDEDED]" data-testid="variant-name">
                  {currentVariant.name}
                </h2>
                <p className="text-sm text-[#A1A1AA] mt-1">{currentVariant.description}</p>
              </div>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  className={`gap-2 border-white/10 text-[#A1A1AA] hover:text-[#EDEDED] ${viewMode === "preview" ? "bg-white/5" : ""}`}
                  onClick={() => setViewMode("preview")}
                  data-testid="view-preview-btn"
                >
                  <Eye className="w-4 h-4" />
                  Preview
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  className={`gap-2 border-white/10 text-[#A1A1AA] hover:text-[#EDEDED] ${viewMode === "code" ? "bg-white/5" : ""}`}
                  onClick={() => setViewMode("code")}
                  data-testid="view-code-btn"
                >
                  <Code2 className="w-4 h-4" />
                  JSON
                </Button>
              </div>
            </div>

            {/* Quality Checks */}
            {qualityResults[activeVariant] && (
              <div className="glass rounded-xl p-4" data-testid="quality-checks">
                <div className="flex items-center gap-2 mb-3">
                  {qualityResults[activeVariant].passed ? (
                    <CheckCircle className="w-4 h-4 text-green-400" />
                  ) : (
                    <AlertTriangle className="w-4 h-4 text-yellow-400" />
                  )}
                  <span className="text-sm font-medium text-[#EDEDED]">
                    Quality Checks {qualityResults[activeVariant].passed ? "Passed" : "Has Warnings"}
                  </span>
                </div>
                {qualityResults[activeVariant].warnings?.length > 0 && (
                  <ul className="space-y-1">
                    {qualityResults[activeVariant].warnings.map((w, i) => (
                      <li key={i} className="text-xs text-yellow-400/80 flex items-center gap-2">
                        <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                        {w}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {/* Content */}
            {viewMode === "preview" ? (
              <div className="space-y-8">
                {(currentVariant.screens || []).map((screen, si) => (
                  <div key={si} className="glass rounded-xl overflow-hidden" data-testid={`screen-${si}`}>
                    <div className="px-4 py-3 border-b border-white/5 flex items-center justify-between">
                      <span className="text-sm font-medium text-[#EDEDED]">{screen.name}</span>
                      <Badge variant="secondary" className="bg-white/5 text-[#52525B] text-xs">
                        {(screen.components || []).length} components
                      </Badge>
                    </div>
                    <div className="p-6">
                      <ScreenPreview
                        screen={screen}
                        brand={project.brand}
                        device={project.device}
                      />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass rounded-xl p-4 overflow-auto max-h-[600px]" data-testid="json-view">
                <pre className="text-xs text-[#A1A1AA] font-mono whitespace-pre-wrap">
                  {JSON.stringify(currentVariant, null, 2)}
                </pre>
              </div>
            )}

            {/* Export Actions */}
            <div className="glass rounded-xl p-6 space-y-4" data-testid="export-section">
              <h3 className="font-heading font-semibold text-[#EDEDED]">Export to Figma</h3>
              
              {!figmaConnected && (
                <div className="flex items-center gap-3 p-3 rounded-lg bg-yellow-500/10 border border-yellow-500/20">
                  <AlertTriangle className="w-4 h-4 text-yellow-400 flex-shrink-0" />
                  <p className="text-sm text-yellow-300">Connect your Figma account to export designs</p>
                </div>
              )}

              <div className="flex flex-wrap gap-3">
                <Button
                  data-testid={`export-figma-btn-${activeVariant}`}
                  onClick={() => handleExport(activeVariant)}
                  disabled={exporting === activeVariant}
                  className="bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white gap-2 shadow-[0_0_15px_rgba(99,102,241,0.3)]"
                >
                  {exporting === activeVariant ? (
                    <span className="flex items-center gap-2">
                      <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                      </svg>
                      Exporting...
                    </span>
                  ) : (
                    <>
                      <Figma className="w-4 h-4" />
                      {figmaConnected ? "Export to Figma" : "Connect & Export"}
                    </>
                  )}
                </Button>
              </div>

              {/* Export Results */}
              {exportResults[activeVariant] && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="space-y-4 pt-4 border-t border-white/5"
                  data-testid="export-results"
                >
                  <p className="text-sm text-green-400 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4" />
                    Export data generated successfully
                  </p>
                  
                  <p className="text-xs text-[#A1A1AA]">
                    {exportResults[activeVariant].export_note}
                  </p>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <Button
                      variant="outline"
                      size="sm"
                      className="gap-2 border-white/10 text-[#A1A1AA] hover:text-[#EDEDED]"
                      onClick={() => downloadFile(
                        exportResults[activeVariant].figma_node_tree,
                        `${currentVariant.name || "variant"}-figma-nodes.json`,
                        "application/json"
                      )}
                      data-testid="download-json-btn"
                    >
                      <Download className="w-4 h-4" />
                      Figma JSON
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      className="gap-2 border-white/10 text-[#A1A1AA] hover:text-[#EDEDED]"
                      onClick={() => downloadFile(
                        exportResults[activeVariant].svg_content,
                        `${currentVariant.name || "variant"}.svg`,
                        "image/svg+xml"
                      )}
                      data-testid="download-svg-btn"
                    >
                      <Download className="w-4 h-4" />
                      SVG File
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      className="gap-2 border-white/10 text-[#A1A1AA] hover:text-[#EDEDED]"
                      onClick={() => copyToClipboard(exportResults[activeVariant].figma_node_tree)}
                      data-testid="copy-json-btn"
                    >
                      <Copy className="w-4 h-4" />
                      Copy JSON
                    </Button>
                  </div>
                </motion.div>
              )}
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
}
