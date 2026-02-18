import { useState, useEffect, useCallback } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, useNavigate, useSearchParams } from "react-router-dom";
import axios from "axios";
import { Toaster, toast } from "sonner";
import LandingPage from "@/components/LandingPage";
import ResultsPage from "@/components/ResultsPage";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

function AppRoutes() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [sessionId] = useState(() => {
    const stored = localStorage.getItem("p2ui_session");
    if (stored) return stored;
    const id = crypto.randomUUID();
    localStorage.setItem("p2ui_session", id);
    return id;
  });
  const [figmaConnected, setFigmaConnected] = useState(false);
  const [figmaUser, setFigmaUser] = useState(null);

  const checkFigmaStatus = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/figma/status/${sessionId}`);
      setFigmaConnected(res.data.connected);
      if (res.data.connected) {
        setFigmaUser({
          name: res.data.user_name,
          email: res.data.user_email,
          img: res.data.user_img_url,
        });
      } else if (res.data.expired) {
        toast.error("Figma session expired. Please reconnect.");
        setFigmaConnected(false);
        setFigmaUser(null);
      }
    } catch {
      // Not connected
    }
  }, [sessionId]);

  useEffect(() => {
    checkFigmaStatus();
  }, [checkFigmaStatus]);

  useEffect(() => {
    if (searchParams.get("figma_connected") === "true") {
      setFigmaConnected(true);
      const user = searchParams.get("figma_user");
      if (user) {
        setFigmaUser({ name: decodeURIComponent(user) });
        toast.success(`Connected to Figma as ${decodeURIComponent(user)}`);
      }
      // Clean URL params
      window.history.replaceState({}, '', window.location.pathname);
    }
    if (searchParams.get("figma_error")) {
      const error = decodeURIComponent(searchParams.get("figma_error"));
      toast.error(`Figma connection failed: ${error}. Check that the callback URL is registered in your Figma app settings.`);
      // Clean URL params
      window.history.replaceState({}, '', window.location.pathname);
    }
  }, [searchParams]);

  const connectFigma = async () => {
    try {
      const currentUrl = window.location.origin;
      const res = await axios.get(`${API}/figma/auth`, {
        params: { session_id: sessionId, redirect_url: currentUrl }
      });
      window.location.href = res.data.auth_url;
    } catch {
      toast.error("Failed to initiate Figma connection");
    }
  };

  const disconnectFigma = async () => {
    try {
      await axios.post(`${API}/figma/disconnect/${sessionId}`);
      setFigmaConnected(false);
      setFigmaUser(null);
      toast.success("Disconnected from Figma");
    } catch {
      toast.error("Failed to disconnect");
    }
  };

  return (
    <Routes>
      <Route
        path="/"
        element={
          <LandingPage
            sessionId={sessionId}
            figmaConnected={figmaConnected}
            figmaUser={figmaUser}
            onConnectFigma={connectFigma}
            onDisconnectFigma={disconnectFigma}
            onGenerate={(projectId) => navigate(`/results/${projectId}`)}
          />
        }
      />
      <Route
        path="/results/:projectId"
        element={
          <ResultsPage
            sessionId={sessionId}
            figmaConnected={figmaConnected}
            figmaUser={figmaUser}
            onConnectFigma={connectFigma}
          />
        }
      />
    </Routes>
  );
}

function App() {
  return (
    <div className="min-h-screen bg-[#050505]">
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: '#121212',
            border: '1px solid #2A2A2A',
            color: '#EDEDED',
          }
        }}
      />
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </div>
  );
}

export default App;
