export default function Settings({ apiUrl, setApiUrl, onClear }) {
  return (
    <div className="card">
      <h3>Settings</h3>
      <label className="row">
        Backend API URL
        <input className="set" value={apiUrl} onChange={(e) => setApiUrl(e.target.value)} />
      </label>
      <button className="btn ghost" onClick={onClear}>Clear history</button>
    </div>
  );
}