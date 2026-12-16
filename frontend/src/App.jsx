import { useState, useEffect, useCallback } from "react";
import "./App.css";
import { DEFAULT_API, checkHealth, detectPlate, fetchHistory, clearHistory } from "./api";
import Sidebar from "./components/Sidebar";
import ViewModal from "./components/ViewModal";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import History from "./pages/History";
import Settings from "./pages/Settings";
import Home from "./pages/Home";

export default function App() {
  const [view, setView] = useState("home"); // home | app
  const [page, setPage] = useState("Dashboard");
  const [history, setHistory] = useState([]);
  const [viewing, setViewing] = useState(null);
  const [apiUrl, setApiUrl] = useState(DEFAULT_API);
  const [status, setStatus] = useState("offline"); // offline | online | test

  const latest = history.length > 0 ? history[0] : null;

  // Load history and backend status
  const refresh = useCallback(async () => {
    try {
      const health = await checkHealth(apiUrl);
      setStatus(health.mock_ai ? "test" : "online");
      setHistory(await fetchHistory(apiUrl));
    } catch {
      setStatus("offline");
    }
  }, [apiUrl]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  // Called from the Upload page. Returns an error message, or "" on success.
  async function handleDetect(file) {
    try {
      const result = await detectPlate(apiUrl, file);
      if (!result.detected) return result.error || "No number plate found.";
      setHistory((h) => [result, ...h]);
      setStatus((s) => (s === "offline" ? "online" : s));
      setPage("Dashboard");
      return "";
    } catch (err) {
      setStatus("offline");
      return err.message === "Failed to fetch"
        ? "Cannot reach the backend. Make sure it is running and the API URL in Settings is correct."
        : err.message;
    }
  }

  async function handleClear() {
    try {
      await clearHistory(apiUrl);
      setHistory([]);
    } catch {
      setStatus("offline");
    }
  }

  const label = {
    offline: "Backend offline",
    online: "Backend connected",
    test: "Backend connected (test AI)",
  }[status];

  if (view === "home") return <Home onStart={() => setView("app")} />;

  return (
    <div className="app">
      <Sidebar page={page} setPage={setPage} onHome={() => setView("home")} />
      <main className="main">
        <div className = "top">
          <h1>{page}</h1>
        </div>

        {page === "Dashboard" && <Dashboard history={history} latest={latest} onView={setViewing} />}
        {page === "Upload" && <Upload onDetect={handleDetect} />}
        {page === "History" && <History history={history} onView={setViewing} />}
        {page === "Settings" && (
          <Settings apiUrl={apiUrl} setApiUrl={setApiUrl} onClear={handleClear} />
        )}
      </main>
      <ViewModal item={viewing} onClose={() => setViewing(null)} />
    </div>
  );
}
