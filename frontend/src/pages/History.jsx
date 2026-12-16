import { useState } from "react";
import HistoryTable from "../components/HistoryTable";

export default function History({ history, onView }) {
  const [query, setQuery] = useState("");
  const rows = history.filter((r) =>
    r.plate.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="card">
      <h3>Detection History</h3>
      <input className="search" placeholder="Search by plate number"
        value={query} onChange={(e) => setQuery(e.target.value)} />
      <div style={{ height: 14 }} />
      <HistoryTable rows={rows} onView={onView} />
    </div>
  );
}