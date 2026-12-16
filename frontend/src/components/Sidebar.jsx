const menu = ["Dashboard", "Upload", "History", "Settings"];

export default function Sidebar({ page, setPage, onHome }) {
  return (
    <aside className="side">
      <h2>ANPR System</h2>
      <small>SmartPlate-ai</small>
      {menu.map((m) => (
        <button key={m} className={page === m ? "on" : ""} onClick={() => setPage(m)}>
          {m}
        </button>
      ))}
      <button onClick={onHome}>← Back to Home</button>
    </aside>
  );
}
