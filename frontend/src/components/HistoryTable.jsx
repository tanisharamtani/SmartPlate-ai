export default function HistoryTable({ rows, onView }) {
  const list = Array.isArray(rows) ? rows : [];

  return (
    <div className="tw">
      <table>
        <thead>
          <tr>
            <th>Date &amp; Time</th>
            <th>Plate Number</th>
            <th>Image</th>
            <th>Confidence</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {list.length === 0 && (
            <tr>
              <td colSpan="5">Koi record nahi mila.</td>
            </tr>
          )}
          {list.map((r, i) => (
            <tr key={r.id ?? i}>
              <td>{r.time}</td>
              <td><b>{r.plate}</b></td>
              <td>
                {r.img ? <img className="thumb" src={r.img} alt="" /> : <span className="thumb" />}
              </td>
              <td>{r.conf}%</td>
              <td>
                <button className="btn ghost" onClick={() => onView && onView(r)}>View</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}