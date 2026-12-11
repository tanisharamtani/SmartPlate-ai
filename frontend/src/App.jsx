import { useState } from "react";
import "./App.css";
import { DEFAULT_API, detectPlate, demoHistory } from "./api";
import Sidebar from "./components/Sidebar";
import ViewModal from "./components/ViewModal";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import History from "./pages/History";
import Settings from "./pages/Settings";

export default function App() {
  const [page, setPage] = useState("Dashboard");
  const [history, setHistory] = useState(demoHistory);
  const [latest, setLatest] = useState(demoHistory[0]);
  const [viewing, setViewing] = useState(null);
  const [apiUrl, setApiUrl] = useState(DEFAULT_API);
  const [online, setOnline] = useState(false);

  // Upload page se call hota hai. Error message return karta hai (agar backend nahi mila)
  async function handleDetect(file, preview) {
    let result;
    let msg = "";
    try {
      result = await detectPlate(apiUrl, file);
      setOnline(true);
    } catch {
      setOnline(false);
      result = { plate: "DL 8C AX 7321", conf: 94 }; // demo result
      msg = "Backend connect nahi hua, demo result dikha raha hu. Settings mein API URL check karo.";
    }
    const item = {
      id: Date.now(),
      time: new Date().toISOString().slice(0, 16).replace("T", " "),
      img: preview,
      ...result,
    };
    setLatest(item);
    setHistory((h) => [item, ...h]);
    setPage("Dashboard");
    return msg;
  }

  return (
    <div className="app">
      <Sidebar page={page} setPage={setPage} />
      <main className="main">
        <div className="top">
          <h1>{page}</h1>
          <span className="pill">
            <i className={online ? "ok" : ""} />
            {online ? "Backend connected" : "Demo mode"}
          </span>
        </div>

        {page === "Dashboard" && <Dashboard history={history} latest={latest} onView={setViewing} />}
        {page === "Upload" && <Upload onDetect={handleDetect} />}
        {page === "History" && <History history={history} onView={setViewing} />}
        {page === "Settings" && (
          <Settings
            apiUrl={apiUrl}
            setApiUrl={setApiUrl}
            onClear={() => { setHistory([]); setLatest(null); }}
          />
        )}
      </main>
      <ViewModal item={viewing} onClose={() => setViewing(null)} />
    </div>
  );
}