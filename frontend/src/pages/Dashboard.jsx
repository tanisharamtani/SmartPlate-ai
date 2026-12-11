import ResultCard from "../components/ResultCard";
import HistoryTable from "../components/HistoryTable";

export default function Dashboard({ history, latest, onView }) {
  const avg = history.length
    ? Math.round(history.reduce((s, r) => s + r.conf, 0) / history.length)
    : 0;

  return (
    <>
      <div className="stats">
        <div className="stat"><b>{history.length}</b><span>Total detections</span></div>
        <div className="stat"><b>{avg}%</b><span>Average confidence</span></div>
        <div className="stat"><b>{latest ? latest.plate : "-"}</b><span>Last plate</span></div>
      </div>
      <ResultCard item={latest} />
      <div className="card">
        <h3>Detection History</h3>
        <HistoryTable rows={history.slice(0, 5)} onView={onView} />
      </div>
    </>
  );
}